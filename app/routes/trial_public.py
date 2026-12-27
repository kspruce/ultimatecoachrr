"""Trial pages for people without an account.

- /trials/join/<token>: register for the trials (anyone with the link)
- /trials/my/<code>: a trialist's own page: dates, answers, their result
- /trials/assess/<code>: a guest assessor's scoring pages
- /trials/code: type in a code instead of following a link

The code in the address is the whole of the access, checked on every request,
so a new code or a removed assessor takes effect straight away. Guest
assessors see names, shirt numbers, match-ups and positions, never contact details,
health notes, decisions or anyone else's scores.
"""
from datetime import date

from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user
from flask_wtf.csrf import generate_csrf

from app import db, limiter
from app.demo import DEMO_SLUG
from app.models.trial import (
    SPLITS, Trial, TrialAssessor, TrialDay, TrialDrillNote, Trialist, TrialNote, TrialScan, TrialSignup, clean_code,
)
from app.utils.email import send_email
from app.utils.theme import team_palette, theme_css
from app.utils.trial_sheets import (
    MAX_SCANS, BadScan, assessors_for, assignment_map, drill_sheets, goes_with, group_for, qr_code, save_scan,
    pitch_for, score_sheets, stays_at, who_on,
)
from app.utils.trials import BadSave, clean_email, day_people, my_sheet, one_line, save_mark, trials_on

bp = Blueprint('trial_public', __name__, url_prefix='/trials')


@bp.after_request
def keep_private(response):
    """These addresses hold codes: keep them out of search engines, shared
    caches and other sites' logs."""
    response.headers['X-Robots-Tag'] = 'noindex'
    response.headers['Referrer-Policy'] = 'same-origin'
    response.headers.setdefault('Cache-Control', 'private, no-cache')
    return response


def _look_only(team):
    """The demo team's trials are open to the whole internet, so nothing sent
    to them is kept: not scribbles, and not anyone's real details. A superadmin
    can, to show it live."""
    return team.slug == DEMO_SLUG and not (current_user.is_authenticated and current_user.is_superadmin)


@bp.before_request
def keep_the_demo_as_it_is():
    args = request.view_args or {}
    if request.method != 'POST' or not ('token' in args or 'code' in args):
        return None
    if 'token' in args:
        trial = Trial.query.filter_by(public_token=args['token']).first()
    else:
        code = clean_code(args['code'])
        person = (Trialist.query.filter_by(access_code=code).first()
                  or TrialAssessor.query.filter_by(access_code=code).first())
        trial = person and person.trial
    if trial is None or not _look_only(trial.team):
        return None
    message = "Just a demo, so that wasn't saved."
    if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify(ok=False, message=message), 422
    flash(message, 'info')
    back = {'trial_public.assess_scans': 'trial_public.assess_day'}.get(request.endpoint, request.endpoint)
    return redirect(url_for(back, **args))


def _page(template, trial, **context):
    """Render in the club's own colours, whoever is (or isn't) logged in."""
    palette = team_palette(trial.team.settings)
    context.update(trial=trial, look_only=_look_only(trial.team), club=trial.team, team_palette=palette, team_theme_css=theme_css(palette))
    if not current_user.is_authenticated:
        context['current_team'] = trial.team
    return render_template(template, **context)


def _live_or_404(trial):
    if trial is None or trial.status == 'draft' or not trials_on(trial.team_organization_id):
        abort(404)
    return trial


# ── Codes ──────────────────────────────────────────────────────────────────

@bp.route('/code', methods=['GET', 'POST'])
@limiter.limit('20 per minute;200 per hour', methods=['POST'])
def enter_code():
    if request.method == 'POST':
        code = clean_code(request.form.get('code'))
        if code and Trialist.query.filter_by(access_code=code).first():
            return redirect(url_for('trial_public.my_page', code=code))
        if code and TrialAssessor.query.filter_by(access_code=code, active=True).first():
            return redirect(url_for('trial_public.assess_home', code=code))
        flash("We don't recognise that code. Check it, or ask the club's captains for a new one.", 'warning')
    return render_template('trials/public/code.html', title='Trials')


@bp.route('/csrf')
def csrf():
    """A fresh form token, for a scoring page left open a long time."""
    return jsonify(token=generate_csrf())


# ── Registering ────────────────────────────────────────────────────────────

def details_from_form(trialist, form):
    """Copy a registration form onto a trialist. A list of problems, empty if it's fine."""
    problems = []
    trialist.name = one_line(form.get('name'), 100)
    if not trialist.name:
        problems.append('Please give a name.')
    trialist.email = clean_email(form.get('email'))
    if (form.get('email') or '').strip() and not trialist.email:
        problems.append("That email address doesn't look right.")
    trialist.phone = one_line(form.get('phone'), 40) or None
    trialist.emergency_contact = one_line(form.get('emergency_contact'), 200) or None
    trialist.matchup = form.get('matchup') if form.get('matchup') in dict(Trialist.MATCHUPS) else None
    trialist.position = form.get('position') if form.get('position') in dict(Trialist.POSITIONS) else None
    if 'shirt' in form:
        text = form['shirt'].strip()
        if text and not (text.isdecimal() and int(text) <= 999):
            problems.append('Shirt numbers go from 0 to 999.')
        else:
            trialist.shirt = int(text) if text else None
    trialist.in_club = bool(form.get('in_club'))
    trialist.experience = (form.get('experience') or '').strip()[:3000] or None
    trialist.needs = (form.get('needs') or '').strip()[:3000] or None
    return problems


def set_answer(trialist, day, status):
    signup = trialist.signup_for(day.id)
    if signup is None:
        signup = TrialSignup(team_organization_id=trialist.team_organization_id, day=day)
        trialist.signups.append(signup)
    signup.status = status
    return signup


def email_page_link(trialist, subject, opening):
    """Email a trialist the link to their page. False if email isn't set up."""
    trial = trialist.trial
    link = url_for('trial_public.my_page', code=trialist.access_code, _external=True)
    contact = f'\nQuestions? Email {trial.contact_email}\n' if trial.contact_email else ''
    return send_email(trialist.email, subject,
                      f'Hi {trialist.name},\n\n{opening}\n\nYour trials page (dates, answers and updates):\n{link}\n\n'
                      f'Your access code: {trialist.code_shown}\n'
                      f'Keep it to yourself: anyone with it can open your page.\n{contact}\n{trial.team.name}\n')


@bp.route('/join/<string:token>', methods=['GET', 'POST'])
@limiter.limit('30 per hour', methods=['POST'])
def join(token):
    trial = _live_or_404(Trial.query.filter_by(public_token=token).first())
    today = date.today()
    choices = [d for d in trial.open_days if d.date >= today]
    can_register = trial.status == 'open' and bool(choices)
    if request.method == 'POST' and can_register:
        if request.form.get('website'):  # hidden from people; bots fill it in
            return redirect(url_for('trial_public.join', token=token))
        trialist = Trialist(team_organization_id=trial.team_organization_id)
        problems = details_from_form(trialist, request.form)
        if not (request.form.get('email') or '').strip():
            problems.append('Please give an email address, so the club can reach you.')
        days = [d for d in choices if str(d.id) in request.form.getlist('days')]
        if not days:
            problems.append('Pick at least one date.')
        if not problems:
            existing = Trialist.query.filter_by(trial_id=trial.id, email=trialist.email).first()
            if existing:
                sent = email_page_link(existing, f'Your page for {trial.name}',
                                       f"You've already registered for {trial.name}. "
                                       'Change your dates or details on your page.')
                flash("You're already registered with that email address. "
                      + ('We\'ve emailed you the link to your page.' if sent
                         else 'Use the link or code you were given, or ask the club for it.'), 'info')
                return redirect(url_for('trial_public.join', token=token))
            trialist.trial = trial
            db.session.add(trialist)
            for day in days:
                set_answer(trialist, day, 'going')
            db.session.commit()
            email_page_link(trialist, f"You're registered for {trial.name}",
                            f"You're registered for {trial.name}: " + ', '.join(
                                f'{d.label} {d.times}'.strip() for d in days) + '.')
            return redirect(url_for('trial_public.my_page', code=trialist.access_code, new=1))
        for problem in problems:
            flash(problem, 'danger')
    return _page('trials/public/join.html', trial, title=trial.name, choices=choices, can_register=can_register,
                 today=today, form=request.form, Trialist=Trialist)


# ── A trialist's own page ──────────────────────────────────────────────────

@bp.route('/my/<string:code>', methods=['GET', 'POST'])
def my_page(code):
    trialist = Trialist.query.filter_by(access_code=clean_code(code)).first_or_404()
    trial = _live_or_404(trialist.trial)
    today = date.today()
    if request.method == 'POST':
        if trial.status == 'finished':
            flash('These trials have finished, so this page can no longer be changed.', 'warning')
        elif request.form.get('action') == 'details':
            was = trialist.email
            problems = details_from_form(trialist, request.form)
            if trialist.email and trialist.email != was and Trialist.query.filter(
                    Trialist.trial_id == trial.id, Trialist.id != trialist.id,
                    Trialist.email == trialist.email).first():
                problems.append('Someone else is registered with that email address.')
            if problems:
                db.session.rollback()
                for problem in problems:
                    flash(problem, 'danger')
            else:
                db.session.commit()
                flash('Your details are saved.', 'success')
        else:
            day = next((d for d in trial.days if str(d.id) == request.form.get('day')), None)
            answer = request.form.get('answer')
            # Closed days are only for people the leaders have invited
            if (day is None or answer not in ('going', 'not_going') or day.date < today
                    or (trialist.signup_for(day.id) is None and (day.invite_only or trial.status != 'open'))):
                abort(404)
            set_answer(trialist, day, answer)
            db.session.commit()
            flash(f'{day.label}: ' + ("see you there!" if answer == 'going' else "thanks for letting us know."),
                  'success')
        return redirect(url_for('trial_public.my_page', code=trialist.access_code))
    return _page('trials/public/my_page.html', trial, title=trial.name, trialist=trialist, today=today,
                 Trialist=Trialist, form=trialist,
                 decided=bool(trial.results_released_at) and trialist.outcome in ('offer', 'no'))


# ── Guest assessors ────────────────────────────────────────────────────────

def _assessor(code):
    """The assessor and trial for a code; 404 once they're removed or the
    trials have finished."""
    assessor = TrialAssessor.query.filter_by(access_code=clean_code(code), active=True).first_or_404()
    trial = assessor.trial
    if trial.status == 'finished' or not trials_on(trial.team_organization_id):
        abort(404)
    return assessor, trial


def _assessor_day(code, day_id):
    assessor, trial = _assessor(code)
    day = TrialDay.query.filter_by(id=day_id, trial_id=trial.id).first_or_404()
    return assessor, day


def scoring_context(day, author_key):
    """What the scoring page needs, for a guest or a leader."""
    scores, notes = my_sheet(day, author_key)
    people, assigned = day_people(day), assignment_map(day)
    drill_notes = (TrialDrillNote.query.filter_by(author_key=author_key)
                   .filter(TrialDrillNote.activity_id.in_([a.id for a in day.activities])).all())
    return {'day': day, 'people': people, 'criteria': day.trial.criteria, 'scores': scores, 'notes': notes,
            'author_key': author_key, 'VERDICTS': TrialNote.VERDICTS,
            'drill_notes': {(n.activity_id, n.trialist_id): n.body for n in drill_notes},
            'watching': {a.id: group_for(assigned, author_key, a) for a in day.watched},
            'stays': {b.id: s for b in day.items if b.is_block and (s := stays_at(assigned, author_key, b))},
            'pitches': {a.id: p for a in day.items if a.has_games and (p := pitch_for(assigned, author_key, a))},
            'start': {'panel': 'score', 'group': goes_with(assigned, author_key)},
            'results': {(r.activity_id, r.trialist_id): r.value for a in day.activities for r in a.results},
            'groups': day.groups}


def print_pages(day, back, only_for=None):
    """The day on paper: the schedule, a notes sheet for each drill and
    assessor, and an overall sheet each. `only_for`: one guest's own."""
    assessors = assessors_for(day.trial)
    only = only_for or (request.args.get('for') if request.args.get('for') in assessors else None)
    part = request.args.get('part')

    def qr(activity=None, key=None, group=None):
        # Leaders only behind it: a guest's own code must never be on paper
        return qr_code(url_for('trials.scans', day_id=day.id, _external=True, activity=activity and activity.id,
                               assessor=key, group=group or None))

    return render_template(
        'trials/print.html', SPLITS=SPLITS, day=day, trial=day.trial, back=back, guest=bool(only_for), assessors=assessors,
        only=only, part=part, qr=qr, people=day_people(day), who=who_on(day, assessors),
        drill_pages=drill_sheets(day, assessors, only) if part in (None, 'drills') else [],
        score_pages=score_sheets(day, assessors, only) if part in (None, 'overall') else [])


def keep_scans(day, author_key, author_name, uploaded_by, back):
    """Save the photos a form sent. JSON for the page's own uploads."""
    ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'
    activity = next((a for a in day.activities if str(a.id) == request.form.get('activity')), None)
    # One group, or both teams of a game: '201 202'
    groups = [int(g) for g in (request.form.get('group') or '').split() if g.isdecimal() and int(g) in day.groups]
    group, other = (groups + [None, None])[:2]
    files = [f for f in request.files.getlist('photos') if f and f.filename]
    problem = None if files else 'Choose a photo first.'
    if TrialScan.query.filter_by(day_id=day.id).count() + len(files) > MAX_SCANS:
        problem = f'There are already {MAX_SCANS} sheets for this date. Delete some first.'
    if not problem:
        try:
            for file in files:
                save_scan(file, day, uploaded_by, activity=activity, author_key=author_key,
                          author_name=author_name, group=group, other_group=other)
        except BadScan as e:
            problem = str(e)
    if problem:
        db.session.rollback()
        if ajax:
            return jsonify(ok=False, message=problem), 422
        flash(problem, 'danger')
        return redirect(back)
    db.session.commit()
    if ajax:
        return jsonify(ok=True)
    flash(f"{len(files)} sheet{'' if len(files) == 1 else 's'} added.", 'success')
    return redirect(back)


def save_response(day, author_key, author_name):
    """Save what a scoring page sent, and say so as JSON."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(ok=False, message='Nothing to save.'), 422
    try:
        save_mark(day, author_key, author_name, data)
    except BadSave as e:
        db.session.rollback()
        return jsonify(ok=False, message=str(e)), 422
    return jsonify(ok=True)


@bp.route('/assess/<string:code>')
def assess_home(code):
    assessor, trial = _assessor(code)
    return _page('trials/public/assess_home.html', trial, title=trial.name, assessor=assessor, today=date.today(),
                 watching={d.id: goes_with(assignment_map(d), f'a{assessor.id}') for d in trial.days})


@bp.route('/assess/<string:code>/days/<int:day_id>')
def assess_day(code, day_id):
    assessor, day = _assessor_day(code, day_id)
    return _page('trials/assess.html', day.trial, title=f'Scoring {day.label}', guest=assessor,
                 back=url_for('trial_public.assess_home', code=assessor.access_code),
                 save_url=url_for('trial_public.assess_save', code=assessor.access_code, day_id=day.id),
                 my_scans=TrialScan.query.filter_by(day_id=day.id, author_key=f'a{assessor.id}').count(),
                 **scoring_context(day, f'a{assessor.id}'))


@bp.route('/assess/<string:code>/days/<int:day_id>/save', methods=['POST'])
def assess_save(code, day_id):
    assessor, day = _assessor_day(code, day_id)
    return save_response(day, f'a{assessor.id}', assessor.name)


@bp.route('/assess/<string:code>/days/<int:day_id>/print')
def assess_print(code, day_id):
    assessor, day = _assessor_day(code, day_id)
    return print_pages(day, back=url_for('trial_public.assess_day', code=assessor.access_code, day_id=day.id),
                       only_for=f'a{assessor.id}')


@bp.route('/assess/<string:code>/days/<int:day_id>/sheets', methods=['POST'])
@limiter.limit('60 per hour')
def assess_scans(code, day_id):
    """A guest's photos of their own paper sheets, for the leaders to type up."""
    assessor, day = _assessor_day(code, day_id)
    return keep_scans(day, f'a{assessor.id}', assessor.name, assessor.name,
                      url_for('trial_public.assess_day', code=assessor.access_code, day_id=day.id))
