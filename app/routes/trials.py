"""Trials, for coaches, captains and team admins: plan the days, run them,
and review everyone afterwards. Players get a 404.

Nothing here touches the roster, seasons or sessions (see
app/models/trial.py). The pages for trialists and guest assessors are in
app/routes/trial_public.py.
"""
import csv
import io
import re
from datetime import date, datetime

from flask import Blueprint, Response, abort, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user

from app import db, login
from app.models.drill import SavedDrill
from app.models.trial import (
    MAX_GROUPS, MAX_MINIS, SPLIT_BASE, SPLITS, Trial, TrialActivity, TrialAssessor, TrialAssignment, TrialCriterion, TrialDay, Trialist, TrialNote, TrialScan, TrialSignup,
    new_code,
)
from app.routes.theory import serve_image
from app.routes.trial_public import (
    details_from_form, email_page_link, keep_scans, print_pages, save_response, scoring_context, set_answer,
)
from app.utils.season import team_squads
from app.utils.team_filter import get_current_team_id, team_row_or_404
from app.utils.trial_games import MAX_PITCHES, MAX_ROUNDS, game_problems, refresh_games
from app.utils.trial_import import read_people
from app.utils.trial_sheets import assessors_for, assignment_map, pitch_for, set_assignments, stays_at, who_on
from app.utils.trials import (
    STARTER_CRITERIA, clean_email, csv_cell, combine_into_teams, day_people, deal_minis, drop_lost_groups, note_columns, notes_by,
    notes_text, one_line, review_rows, set_count, shared_shirts, split_groups, summarise, tests, trials_on,
)

bp = Blueprint('trials', __name__, url_prefix='/trials')

NEW_CRITERIA_ROWS = 3
MAX_STATIONS = 12


@bp.before_request
def check_access():
    if not current_user.is_authenticated:
        return login.unauthorized()
    if not current_user.is_coach or not trials_on(get_current_team_id()):
        abort(404)


def _me():
    """(author key, name) for a leader scoring with their own login."""
    player = current_user.player
    return f'u{current_user.id}', (player.name if player else current_user.username)[:100]


def _int(text, low, high):
    try:
        value = int(text)
    except (TypeError, ValueError):
        return None
    return value if low <= value <= high else None


# ── Trials ─────────────────────────────────────────────────────────────────

@bp.route('/')
def index():
    trials = (Trial.query.filter_by(team_organization_id=get_current_team_id())
              .order_by(Trial.created_at.desc(), Trial.id.desc()).all())
    return render_template('trials/index.html', title='Trials', trials=trials, today=date.today())


def _save_trial(trial):
    f = request.form
    name = one_line(f.get('name'), 120)
    problems = [] if name else ['Give the trials a name.']
    email = clean_email(f.get('contact_email'))
    if (f.get('contact_email') or '').strip() and not email:
        problems.append("That contact email doesn't look right.")
    trial.name = name
    trial.description = (f.get('description') or '').strip()[:10000] or None
    trial.contact_email = email
    trial.teams = ', '.join(one_line(t, 60) for t in (f.get('teams') or '').split(',') if t.strip())[:200] or None
    return problems


@bp.route('/new', methods=['GET', 'POST'])
def new():
    team_id = get_current_team_id()
    trial = Trial(team_organization_id=team_id, created_by_id=current_user.id, status='draft')
    if request.method == 'POST':
        problems = _save_trial(trial)
        if not problems:
            for n, (name, description) in enumerate(STARTER_CRITERIA):
                trial.criteria.append(TrialCriterion(team_organization_id=team_id, position=n, name=name,
                                                     description=description))
            db.session.add(trial)
            db.session.commit()
            flash(f'{trial.name} created. Add the first date.', 'success')
            return redirect(url_for('trials.new_day', trial_id=trial.id))
        for problem in problems:
            flash(problem, 'danger')
    else:
        trial.teams = ', '.join(s.name for s in team_squads(team_id))[:200]
    return render_template('trials/form.html', title='New trials', trial=trial, is_new=True)


@bp.route('/<int:trial_id>')
def view(trial_id):
    trial = team_row_or_404(Trial, trial_id)
    return render_template('trials/view.html', title=trial.name, trial=trial, today=date.today(),
                           join_url=url_for('trial_public.join', token=trial.public_token, _external=True),
                           code_url=url_for('trial_public.enter_code', _external=True))


@bp.route('/<int:trial_id>/edit', methods=['GET', 'POST'])
def edit(trial_id):
    trial = team_row_or_404(Trial, trial_id)
    if request.method == 'POST':
        with db.session.no_autoflush:
            problems = _save_trial(trial) + _save_criteria(trial)
        if not problems:
            db.session.commit()
            flash('Saved.', 'success')
            return redirect(url_for('trials.view', trial_id=trial.id))
        db.session.rollback()
        for problem in problems:
            flash(problem, 'danger')
        return redirect(url_for('trials.edit', trial_id=trial.id))
    return render_template('trials/form.html', title=f'Edit {trial.name}', trial=trial, is_new=False,
                           new_rows=NEW_CRITERIA_ROWS)


def _save_criteria(trial):
    """The scoring list: rename in place, clear a name to drop it, add at the
    end. One that already has scores can't be dropped by accident."""
    f, problems = request.form, []
    for criterion in list(trial.criteria):
        if f'name_{criterion.id}' not in f:
            continue
        name = one_line(f.get(f'name_{criterion.id}'), 60)
        if name:
            criterion.name = name
            criterion.description = one_line(f.get(f'desc_{criterion.id}'), 300) or None
        elif criterion.scores:
            problems.append(f'{criterion.name} already has scores, so it stays. Rename it instead.')
        else:
            trial.criteria.remove(criterion)
    position = max([c.position for c in trial.criteria], default=-1) + 1
    for n in range(NEW_CRITERIA_ROWS):
        name = one_line(f.get(f'new_name_{n}'), 60)
        if name:
            trial.criteria.append(TrialCriterion(
                team_organization_id=trial.team_organization_id, position=position + n, name=name,
                description=one_line(f.get(f'new_desc_{n}'), 300) or None))
    return problems


@bp.route('/<int:trial_id>/status', methods=['POST'])
def set_status(trial_id):
    trial = team_row_or_404(Trial, trial_id)
    status = request.form.get('status')
    if status not in Trial.STATUS_LABELS:
        abort(400)
    trial.status = status
    db.session.commit()
    flash({'draft': 'Back to a draft: the public pages are hidden.',
           'open': 'Registration is open. Share the link below.',
           'closed': 'Registration is closed. People already registered keep their pages.',
           'finished': "Finished: guest assessors' codes no longer work."}[status], 'success')
    return redirect(url_for('trials.view', trial_id=trial.id))


@bp.route('/<int:trial_id>/delete', methods=['POST'])
def delete(trial_id):
    trial = team_row_or_404(Trial, trial_id)
    name = trial.name
    db.session.delete(trial)
    db.session.commit()
    flash(f'{name} and everything in it was deleted.', 'success')
    return redirect(url_for('trials.index'))


# ── Guest assessors ────────────────────────────────────────────────────────

@bp.route('/<int:trial_id>/assessors', methods=['POST'])
def add_assessor(trial_id):
    trial = team_row_or_404(Trial, trial_id)
    name, email = one_line(request.form.get('name'), 100), clean_email(request.form.get('email'))
    if not name or ((request.form.get('email') or '').strip() and not email):
        flash('Give the assessor a name, and check their email address.', 'danger')
        return redirect(url_for('trials.view', trial_id=trial.id, _anchor='assessors'))
    assessor = TrialAssessor(team_organization_id=trial.team_organization_id, trial=trial, name=name, email=email,
                             access_code=new_code(), active=True)
    db.session.add(assessor)
    db.session.commit()
    from app.utils.email import send_email
    link = url_for('trial_public.assess_home', code=assessor.access_code, _external=True)
    sent = email and send_email(
        email, f'Assessing at {trial.name}',
        f'Hi {name},\n\nThanks for helping at {trial.name}. This is your own link for the run sheet and scoring; '
        f'no account needed:\n{link}\n\nYour access code: {assessor.code_shown}\n'
        f'Please keep it to yourself.\n\n{trial.team.name}\n')
    flash(f'{name} added' + (' and emailed their link.' if sent else '. Send them their link below.'), 'success')
    return redirect(url_for('trials.view', trial_id=trial.id, _anchor='assessors'))


@bp.route('/assessors/<int:assessor_id>/access', methods=['POST'])
def assessor_access(assessor_id):
    """Stop an assessor's code working, or give them a new one."""
    assessor = team_row_or_404(TrialAssessor, assessor_id)
    assessor.active = request.form.get('active') == '1'
    if assessor.active:
        assessor.access_code = new_code()
    db.session.commit()
    flash(f'{assessor.name} has a new link; the old one no longer works.' if assessor.active
          else f"{assessor.name}'s link no longer works. Their scores are kept.", 'success')
    return redirect(url_for('trials.view', trial_id=assessor.trial_id, _anchor='assessors'))


# ── Days ───────────────────────────────────────────────────────────────────

def _save_day(day):
    f, problems = request.form, []
    try:
        day.date = datetime.strptime(f.get('date') or '', '%Y-%m-%d').date()
    except ValueError:
        problems.append('Pick a date.')
    for field in ('start_time', 'end_time'):
        try:
            setattr(day, field, datetime.strptime(f[field][:5], '%H:%M').time() if f.get(field) else None)
        except ValueError:
            problems.append('Times look like 10:00.')
    if day.start_time and day.end_time and day.end_time <= day.start_time:
        problems.append('The end time should be after the start.')
    day.location = one_line(f.get('location'), 200) or None
    day.invite_only = bool(f.get('invite_only'))
    day.show_plan = bool(f.get('show_plan'))
    day.info = (f.get('info') or '').strip()[:5000] or None
    day.coach_notes = (f.get('coach_notes') or '').strip()[:5000] or None
    return problems


@bp.route('/<int:trial_id>/days/new', methods=['GET', 'POST'])
def new_day(trial_id):
    trial = team_row_or_404(Trial, trial_id)
    day = TrialDay(team_organization_id=trial.team_organization_id)
    if request.method == 'POST':
        problems = _save_day(day)
        if not problems:
            day.trial_id = trial.id
            db.session.add(day)
            db.session.commit()
            flash(f'{day.label} added.', 'success')
            if request.form.get('another'):
                return redirect(url_for('trials.new_day', trial_id=trial.id))
            return redirect(url_for('trials.view', trial_id=trial.id))
        for problem in problems:
            flash(problem, 'danger')
    elif trial.days:  # usually the same place and time as the last one
        last = trial.days[-1]
        day.start_time, day.end_time, day.location, day.info = (last.start_time, last.end_time, last.location,
                                                                last.info)
    return render_template('trials/day_form.html', title='Add a date', trial=trial, day=day, is_new=True)


@bp.route('/days/<int:day_id>/edit', methods=['GET', 'POST'])
def edit_day(day_id):
    day = team_row_or_404(TrialDay, day_id)
    if request.method == 'POST':
        with db.session.no_autoflush:
            problems = _save_day(day)
        if not problems:
            db.session.commit()
            flash('Saved.', 'success')
            return redirect(url_for('trials.day', day_id=day.id))
        db.session.rollback()
        for problem in problems:
            flash(problem, 'danger')
        return redirect(url_for('trials.edit_day', day_id=day.id))
    return render_template('trials/day_form.html', title=f'Edit {day.label}', trial=day.trial, day=day, is_new=False)


@bp.route('/days/<int:day_id>/delete', methods=['POST'])
def delete_day(day_id):
    day = team_row_or_404(TrialDay, day_id)
    trial_id, label = day.trial_id, day.label
    db.session.delete(day)
    db.session.commit()
    flash(f'{label} was deleted.', 'success')
    return redirect(url_for('trials.view', trial_id=trial_id))


@bp.route('/days/<int:day_id>')
def day(day_id):
    """The day: its run sheet, and the register with shirt numbers and groups."""
    day = team_row_or_404(TrialDay, day_id)
    drills = (SavedDrill.query.filter_by(team_organization_id=day.team_organization_id)
              .order_by(SavedDrill.title).all())
    signups = sorted(day.signups, key=lambda s: (s.status == 'not_going', s.trialist.name.lower()))
    return render_template('trials/day.html', title=day.label, trial=day.trial, day=day, drills=drills,
                           signups=signups, kinds=TrialActivity.KINDS, SPLITS=SPLITS,
                           shared=shared_shirts(day_people(day)),
                           problems={a.id: game_problems(day, a) for a in day.items if a.has_games},
                           copy_from=[d for d in day.trial.days if d.id != day.id and d.activities])


# ── Run sheet ──────────────────────────────────────────────────────────────

def _drill(activity, picked):
    if not (picked or '').isdigit():
        return None
    return SavedDrill.query.filter_by(id=int(picked), team_organization_id=activity.team_organization_id).first()


def _set_split(activity):
    """Which way people are split for it. Whoever was watching one of the
    other split's groups has to be set again."""
    split = request.form.get('split')
    if split not in SPLIT_BASE or split == activity.split:
        return
    activity.split = split
    for row in list(activity.assignments):
        if 0 < row.group < TrialAssignment.PITCH:
            activity.day.assignments.remove(row)


def _set_pitches(activity):
    """Turn a game into a rotation across pitches, or back into one game."""
    f = request.form
    activity.pitches = _int(f.get('pitches'), 1, MAX_PITCHES)
    if not activity.pitches:
        activity.rounds = activity.filmed = activity.swap_minutes = None
        return
    activity.kind = 'game'
    activity.rounds = _int(f.get('rounds'), 1, MAX_ROUNDS) or 3
    activity.swap_minutes = _int(f.get('swap_minutes'), 1, 60)
    wanted = sorted({int(n) for n in re.findall(r'\d{1,3}', f.get('filmed') or '')})
    activity.filmed = [n for n in wanted if 1 <= n <= activity.pitches] or None
    if len(activity.filmed or []) < len(wanted):
        flash(f"{activity.title} has {activity.pitches} pitch{'' if activity.pitches == 1 else 'es'}, "
              "so check which are filmed.", 'warning')


def _redraw(day, again=None):
    """After anything that could change who's in the games."""
    drop_lost_groups(day)
    for title in refresh_games(day, again):
        flash(f"{title}: the games you'd changed by hand have been worked out again, because the teams, pitches or "
              'rounds changed.', 'warning')


def _save_block(block):
    f = request.form
    block.title = one_line(f.get('title'), 120) or 'Stations'
    block.minutes = _int(f.get('minutes'), 1, 600)
    block.swap_minutes = _int(f.get('swap_minutes'), 1, 60)
    _set_split(block)
    return True


def _save_activity(activity):
    f = request.form
    if activity.is_block:
        return _save_block(activity)
    drill = _drill(activity, f.get('drill'))
    title = one_line(f.get('title'), 120) or (drill.title if drill else '')
    if not title:
        return False
    activity.title = title
    activity.saved_drill_id = drill.id if drill else None
    activity.kind = f.get('kind') if f.get('kind') in TrialActivity.KIND_KEYS else 'drill'
    if not activity.parent_id:  # a station's time is its block's
        activity.minutes = _int(f.get('minutes'), 1, 600) or (drill.recommended_duration if drill else None)
        _set_split(activity)
        _set_pitches(activity)
    activity.look_for = (f.get('look_for') or '').strip()[:2000] or None
    activity.result_unit = one_line(f.get('result_unit'), 20) or None
    activity.lower_is_better = bool(f.get('lower_is_better'))
    return True


def _to_day(day, anchor='plan'):
    return redirect(url_for('trials.day', day_id=day.id, _anchor=anchor))


@bp.route('/days/<int:day_id>/activities', methods=['POST'])
def add_activity(day_id):
    """An item for the run sheet, or with `block`, another station for one."""
    day = team_row_or_404(TrialDay, day_id)
    activity = TrialActivity(team_organization_id=day.team_organization_id, split='groups', position=_next(day))
    if request.form.get('block'):
        block = next((a for a in day.items if a.is_block and str(a.id) == request.form['block']), None)
        if block is None:
            abort(404)
        if len(block.stations) >= MAX_STATIONS:
            flash(f'A block can have up to {MAX_STATIONS} stations.', 'danger')
            return _to_day(day)
        activity.parent_id = block.id
    if _save_activity(activity):
        day.activities.append(activity)
        _redraw(day)
        db.session.commit()
    else:
        flash('Pick a drill or give it a title.', 'danger')
    return _to_day(day)


def _next(day):
    return max([a.position for a in day.activities], default=-1) + 1


@bp.route('/days/<int:day_id>/stations', methods=['POST'])
def add_stations(day_id):
    """A block of stations, with its first few drills."""
    day, f = team_row_or_404(TrialDay, day_id), request.form
    own = {'team_organization_id': day.team_organization_id}
    block = TrialActivity(kind=TrialActivity.BLOCK, position=_next(day), split='groups', **own)
    found = []
    for picked, title in list(zip(f.getlist('drill'), f.getlist('station')))[:MAX_STATIONS]:
        drill, title = _drill(block, picked), one_line(title, 120)
        if drill or title:
            found.append(TrialActivity(kind='drill', title=title or drill.title, saved_drill=drill, split='groups',
                                       position=len(found), **own))
    if not found:
        flash('Pick at least one drill for the stations.', 'danger')
        return _to_day(day)
    _save_block(block)
    day.activities.append(block)
    for station in found:
        station.parent = block
        day.activities.append(station)
    db.session.commit()
    return _to_day(day)


@bp.route('/activities/<int:activity_id>', methods=['POST'])
def change_activity(activity_id):
    activity = team_row_or_404(TrialActivity, activity_id)
    day, action = activity.day, request.form.get('action')
    if action == 'delete':
        for row in [*activity.stations, activity]:
            day.activities.remove(row)
    elif action in ('up', 'down'):
        rows = list(activity.parent.stations if activity.parent else day.items)
        i = rows.index(activity)
        j = i + (-1 if action == 'up' else 1)
        if 0 <= j < len(rows):
            rows[i], rows[j] = rows[j], rows[i]
        for n, row in enumerate(rows):
            row.position = n
    elif activity.results and not one_line(request.form.get('result_unit'), 20):
        flash(f'{activity.title} already has results, so it still needs a unit.', 'danger')
        return _to_day(day)
    elif not _save_activity(activity):
        flash('Pick a drill or give it a title.', 'danger')
        return _to_day(day)
    _redraw(day)
    db.session.commit()
    return _to_day(day)


@bp.route('/activities/<int:activity_id>/games', methods=['POST'])
def change_games(activity_id):
    """Change a rotation by hand (x_<round>_<pitch>_a and _b), or `again` for
    a different one."""
    activity, f = team_row_or_404(TrialActivity, activity_id), request.form
    day = activity.day
    if not activity.has_games:
        abort(404)
    if f.get('action') == 'again':
        _redraw(day, again=activity)
    else:
        teams = set(day.groups_in(activity.split))

        def game(number, pitch):
            pair = [_int(f.get(f'x_{number}_{pitch}_{side}'), 1, 999) for side in 'ab']
            return pair if set(pair) <= teams and pair[0] != pair[1] else None
        activity.fixtures = {**(activity.fixtures or {}), 'by_hand': True, 'games': [
            [game(n, p) for p in range(1, activity.pitches + 1)] for n in range(1, activity.rounds + 1)]}
        flash('Games saved.', 'success')
    db.session.commit()
    return _to_day(day, f'item-{activity.id}')


@bp.route('/days/<int:day_id>/copy-plan', methods=['POST'])
def copy_plan(day_id):
    day = team_row_or_404(TrialDay, day_id)
    source = next((d for d in day.trial.days if str(d.id) == request.form.get('from')), None)
    if source is None or source.id == day.id:
        abort(404)
    start, copies = _next(day), {}
    for n, a in enumerate(source.in_order):
        copies[a.id] = TrialActivity(
            team_organization_id=day.team_organization_id, position=start + n, kind=a.kind, title=a.title,
            minutes=a.minutes, swap_minutes=a.swap_minutes, split=a.split, saved_drill_id=a.saved_drill_id,
            look_for=a.look_for, result_unit=a.result_unit, lower_is_better=a.lower_is_better,
            pitches=a.pitches, rounds=a.rounds, filmed=a.filmed, parent=copies.get(a.parent_id))
        day.activities.append(copies[a.id])
    _redraw(day)
    db.session.commit()
    flash(f'Copied the run sheet from {source.label}.', 'success')
    return _to_day(day)


# ── On the day ─────────────────────────────────────────────────────────────

@bp.route('/signups/<int:signup_id>/check-in', methods=['POST'])
def check_in(signup_id):
    signup = team_row_or_404(TrialSignup, signup_id)
    signup.attended = request.form.get('attended') == '1'
    if signup.attended:
        signup.status = 'going'
    db.session.commit()
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify(ok=True, here=sum(1 for s in signup.day.signups if s.attended))
    return _to_day(signup.day, 'register')


@bp.route('/days/<int:day_id>/shirts', methods=['POST'])
def shirts(day_id):
    """Everyone's shirt number in one go, for those who didn't give theirs."""
    day, wrong = team_row_or_404(TrialDay, day_id), []
    for signup in day.signups:
        text = request.form.get(f'n_{signup.trialist_id}')
        if text is None:
            continue
        number = _int(text, 0, 999)
        if text.strip() and number is None:
            wrong.append(signup.trialist.name)
        else:
            signup.trialist.shirt = number
    db.session.commit()
    if wrong:
        flash('Shirt numbers go from 0 to 999. Not saved for ' + ', '.join(wrong) + '.', 'danger')
    else:
        flash('Shirt numbers saved.', 'success')
    return _to_day(day, 'register')


def _split():
    split = request.form.get('split') or 'groups'
    if split not in SPLIT_BASE:
        abort(400)
    return split


def _to_groups(day, tab):
    return redirect(url_for('trials.groups', day_id=day.id, tab=tab))


def _counts(day, split):
    """How many groups the form asks for: (count, MMP count), or None."""
    low = 0 if split == 'matchup' else 1
    count, mmp = _int(request.form.get('count'), low, MAX_MINIS if split == 'minis' else MAX_GROUPS), 0
    if split == 'matchup':
        mmp = _int(request.form.get('mmp_count'), 0, MAX_GROUPS)
    return None if count is None or mmp is None else (count, mmp)


@bp.route('/days/<int:day_id>/groups', methods=['GET', 'POST'])
def groups(day_id):
    """A tab for each way of splitting people (SPLITS), and one for who
    watches whom. A POST here makes even groups; `save_groups` keeps changes
    made by hand."""
    day = team_row_or_404(TrialDay, day_id)
    if request.method == 'GET':
        tab = request.args.get('tab')
        tab = tab if tab in SPLIT_BASE or tab == 'assessors' else 'groups'
        assessors, assigned = assessors_for(day.trial), assignment_map(day)
        return render_template('trials/groups.html', title='Groups & assessors', trial=day.trial, day=day, tab=tab,
                               SPLITS=SPLITS, BASE=SPLIT_BASE, people=day_people(day), assessors=assessors,
                               assigned=assigned, who=who_on(day, assessors),
                               stays={(key, b.id): s.id for key in assessors for b in day.items if b.is_block
                                      if (s := stays_at(assigned, key, b))},
                               pitches={(key, a.id): p for key in assessors for a in day.items if a.has_games
                                        if (p := pitch_for(assigned, key, a))})
    split = _split()
    size = _int(request.form.get('size'), 2, 15) if split == 'minis' else None
    counts = None if split == 'minis' else _counts(day, split)
    if counts is None and size is None:
        flash('Choose from 2 to 15 players a team.' if split == 'minis' else f'Choose up to {MAX_GROUPS} groups.', 'danger')
    else:
        if size:
            deal_minis(day, size, bool(request.form.get('apart')))
        else:
            split_groups(day, split, *counts)
        _redraw(day)
        db.session.commit()
        left = sum(1 for s in day_people(day) if not s.group_in(split))
        if left and (split == 'matchup' or request.form.get('apart')):
            flash(f"{left} not placed, because we don't know who they match up with or there's no group for them. "
                  'Put them in one below.', 'warning')
    return _to_groups(day, split)


@bp.route('/days/<int:day_id>/groups/save', methods=['POST'])
def save_groups(day_id):
    """One split's names, numbers and members."""
    day, f, split = team_row_or_404(TrialDay, day_id), request.form, _split()
    counts = _counts(day, split)
    if counts is None:
        flash(f'Choose up to {MAX_MINIS if split == "minis" else MAX_GROUPS} groups.', 'danger')
        return _to_groups(day, split)
    for signup in day.signups:  # out of the way, so the numbers left are the ones asked for
        if f'g_{signup.id}' in f:
            signup.put_in(split, None)
    set_count(day, split, *counts)
    if split == 'matchup':
        keep = set(range(101, 101 + counts[0])) | set(range(151, 151 + counts[1]))
    else:
        keep = set(range(SPLIT_BASE[split] + 1, SPLIT_BASE[split] + counts[0] + 1))
    for signup in day.signups:
        wanted = _int(f.get(f'g_{signup.id}'), 1, 999)
        if wanted in keep:
            signup.put_in(split, wanted)
        elif signup.group_in(split) not in keep:
            signup.put_in(split, None)
    names = {n: name for n, name in (day.group_names or {}).items() if int(n) in day.groups}
    for n in keep:
        if f'name_{n}' in f:
            names.pop(str(n), None)
            day.group_names = names or None
            name = one_line(f[f'name_{n}'], 30)
            if name and name != day.group_name(n) and not re.fullmatch(r'[FM]MP( \d+)?', name):
                names = {**names, str(n): name}
    day.group_names = names or None
    _redraw(day)
    db.session.commit()
    flash('Saved.', 'success')
    return _to_groups(day, split)


@bp.route('/days/<int:day_id>/groups/combine', methods=['POST'])
def combine_groups(day_id):
    """Scrim teams from whole groups: t_<group> says which team it joins."""
    day, split = team_row_or_404(TrialDay, day_id), _split()
    teams = {g: _int(request.form.get(f't_{g}'), 1, MAX_GROUPS) for g in day.groups_in(split)}
    teams = {g: t for g, t in teams.items() if t}
    if split in ('teams', 'minis') or not teams:
        flash('Choose a team for at least one group.', 'danger')
    else:
        combine_into_teams(day, split, teams)
        _redraw(day)
        db.session.commit()
        flash('Teams made. Move anyone by hand below.', 'success')
    return _to_groups(day, 'teams')


@bp.route('/days/<int:day_id>/assessors', methods=['POST'])
def save_assessors(day_id):
    """Who each assessor goes round with, and any item where that changes:
    blank (their own group), a group, 0 everyone, -1 not watching,
    s<station id> to stay at one station of a block, or p<n> at a pitch."""
    day, f = team_row_or_404(TrialDay, day_id), request.form
    assessors, wanted = assessors_for(day.trial), []
    for key in assessors:
        for split, base in SPLIT_BASE.items():
            group = _int(f.get(f'w_{key}_{split}'), 0, 999)
            if group in (base, *day.groups_in(split)):
                wanted.append((key, None, group))
        for item in day.items:
            choice = f.get(f'w_{key}_{item.id}') or ''
            station = next((s for s in item.stations if choice == f's{s.id}'), None)
            group = _int(choice, -1, 999)
            pitch = _int(choice[1:], 1, item.pitches) if choice[:1] == 'p' and item.has_games else None
            if pitch:
                wanted.append((key, item.id, TrialAssignment.PITCH + pitch))
            elif station:
                wanted.append((key, station.id, 0))
            elif group in (-1, 0, *day.groups_in(item.split)):
                wanted.append((key, item.id, group))
    set_assignments(day, assessors, wanted)
    db.session.commit()
    flash('Saved.', 'success')
    return _to_groups(day, 'assessors')


# ── Paper ──────────────────────────────────────────────────────────────────

@bp.route('/days/<int:day_id>/print')
def print_day(day_id):
    return print_pages(team_row_or_404(TrialDay, day_id), back=url_for('trials.day', day_id=day_id))


@bp.route('/days/<int:day_id>/sheets', methods=['GET', 'POST'])
def scans(day_id):
    """Photos of filled-in sheets: add them, then type them up. The QR code
    on a printed sheet opens this with its drill, assessor and group chosen."""
    day = team_row_or_404(TrialDay, day_id)
    assessors = assessors_for(day.trial)
    if request.method == 'POST':
        key = request.form.get('assessor')
        if key not in assessors:
            abort(400)
        return keep_scans(day, key, assessors[key], _me()[1], url_for('trials.scans', day_id=day.id))
    chosen = {'activity': request.args.get('activity', ''), 'group': request.args.get('group', ''),
              'assessor': request.args.get('assessor') if request.args.get('assessor') in assessors else _me()[0]}
    return render_template('trials/scans.html', title='Paper sheets', trial=day.trial, day=day,
                           assessors=assessors, chosen=chosen)


@bp.route('/sheets/<int:scan_id>', methods=['GET', 'POST'])
def scan(scan_id):
    """Type up a sheet beside its picture. What's saved is the assessor's
    whose sheet it is, exactly as if they'd scored on their phone."""
    scan = team_row_or_404(TrialScan, scan_id)
    day = scan.day
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'delete':
            db.session.delete(scan)
            flash('Picture deleted. Anything typed up from it is kept.', 'success')
        elif action in ('done', 'undo'):
            scan.typed_up = action == 'done'
        else:
            abort(400)
        db.session.commit()
        return redirect(url_for('trials.scans', day_id=day.id))
    context = scoring_context(day, scan.author_key)
    sheet = scan.activity
    if sheet and sheet.is_block:  # a round of the stations: start at the first
        sheet = next(iter(sheet.stations), None)
    context['start'] = {'panel': f'note-{sheet.id}' if sheet else 'score', 'group': scan.groups_text}
    return render_template('trials/assess.html', title='Type up a sheet', trial=day.trial, guest=None, scan=scan,
                           back=url_for('trials.scans', day_id=day.id),
                           save_url=url_for('trials.scan_save', scan_id=scan.id), **context)


@bp.route('/sheets/<int:scan_id>/save', methods=['POST'])
def scan_save(scan_id):
    scan = team_row_or_404(TrialScan, scan_id)
    return save_response(scan.day, scan.author_key, scan.author_name)


@bp.route('/sheets/<int:scan_id>/file')
def scan_file(scan_id):
    return serve_image(team_row_or_404(TrialScan, scan_id))


@bp.route('/days/<int:day_id>/assess')
def assess(day_id):
    day = team_row_or_404(TrialDay, day_id)
    return render_template('trials/assess.html', title=f'Scoring {day.label}', trial=day.trial, guest=None,
                           back=url_for('trials.day', day_id=day.id),
                           save_url=url_for('trials.assess_save', day_id=day.id), **scoring_context(day, _me()[0]))


@bp.route('/days/<int:day_id>/assess/save', methods=['POST'])
def assess_save(day_id):
    return save_response(team_row_or_404(TrialDay, day_id), *_me())


# ── People ─────────────────────────────────────────────────────────────────

@bp.route('/<int:trial_id>/people')
def people(trial_id):
    trial = team_row_or_404(Trial, trial_id)
    return render_template('trials/people.html', title='Trialists', trial=trial, Trialist=Trialist)


def _picked_days(trial):
    return [d for d in trial.days if str(d.id) in request.form.getlist('days')]


def _put_on(trialist, days):
    """Added by a leader: invited to closed days, down as coming to open ones."""
    for day in days:
        if trialist.signup_for(day.id) is None:
            set_answer(trialist, day, 'invited' if day.invite_only else 'going')


@bp.route('/<int:trial_id>/people/add', methods=['POST'])
def add_people(trial_id):
    """One person or many: a line each, or pasted from a spreadsheet with its
    headings (app/utils/trial_import.py). Anyone whose email is already
    registered keeps their own details and is just added to the dates."""
    trial = team_row_or_404(Trial, trial_id)
    days, added, updated = _picked_days(trial), 0, 0
    by_email = {t.email: t for t in trial.trialists if t.email}
    found, skipped = read_people(request.form.get('people') or '')
    for details in found:
        email = details['email']
        trialist = by_email.get(email) if email else None
        if trialist is None:
            trialist = Trialist(team_organization_id=trial.team_organization_id, access_code=new_code(), **details)
            trial.trialists.append(trialist)
            if email:
                by_email[email] = trialist
            added += 1
        else:
            updated += 1
            if trialist.shirt is None:
                trialist.shirt = details.get('shirt')
        _put_on(trialist, days)
    db.session.commit()
    flash(f'{added} added' + (f', {updated} already registered' if updated else '') + '.',
          'success' if added or updated else 'warning')
    if skipped:
        flash('Not added, check these lines (name, email, phone): ' + ' | '.join(skipped[:5]), 'warning')
    return redirect(url_for('trials.people', trial_id=trial.id))


@bp.route('/people/<int:trialist_id>', methods=['GET', 'POST'])
def person(trialist_id):
    """One trialist: every score and note, the decision, and their details."""
    trialist = team_row_or_404(Trialist, trialist_id)
    trial = trialist.trial
    if request.method == 'POST':
        f, action = request.form, request.form.get('action')
        if action == 'decision':
            _decide(trialist, f.get('outcome'), f.get('outcome_team'))
            trialist.tier = _int(f.get('tier'), 1, 3)
            trialist.work_on = (f.get('work_on') or '').strip()[:2000] or None
            trialist.private_note = (f.get('private_note') or '').strip()[:5000] or None
            trialist.feedback = (f.get('feedback') or '').strip()[:5000] or None
        elif action == 'details':
            with db.session.no_autoflush:
                problems = details_from_form(trialist, f)
                for day in trial.days:
                    wanted, signup = f.get(f'day_{day.id}'), trialist.signup_for(day.id)
                    if wanted in TrialSignup.STATUS_LABELS:
                        set_answer(trialist, day, wanted)
                    elif wanted == '' and signup and not signup.attended:
                        trialist.signups.remove(signup)
            if problems:
                db.session.rollback()
                for problem in problems:
                    flash(problem, 'danger')
                return redirect(url_for('trials.person', trialist_id=trialist.id))
        elif action == 'new_code':
            trialist.access_code = new_code()
        else:
            abort(400)
        db.session.commit()
        flash('Saved.', 'success')
        return redirect(url_for('trials.person', trialist_id=trialist.id))
    authors = {}
    for s in trialist.scores:
        authors.setdefault((s.day_id, s.author_key), {'name': s.author_name, 'scores': {}})['scores'][
            s.criterion_id] = s.score
    order = [r['trialist'].id for r in review_rows(trial)]
    i = order.index(trialist.id)
    return render_template('trials/person.html', title=trialist.name, trial=trial, trialist=trialist,
                           row=summarise(trialist, trial.criteria), authors=authors, tests=tests(trial),
                           written=[(day, name, notes_by(trialist, day, key)) for day, key, name in note_columns(trial)],
                           Trialist=Trialist, TrialSignup=TrialSignup, form=trialist,
                           previous=order[i - 1] if i else None, next=order[i + 1] if i + 1 < len(order) else None,
                           my_url=url_for('trial_public.my_page', code=trialist.access_code, _external=True))


@bp.route('/people/<int:trialist_id>/delete', methods=['POST'])
def delete_person(trialist_id):
    trialist = team_row_or_404(Trialist, trialist_id)
    trial_id, name = trialist.trial_id, trialist.name
    db.session.delete(trialist)
    db.session.commit()
    flash(f'{name}, their details and their scores were deleted.', 'success')
    return redirect(url_for('trials.people', trial_id=trial_id))


# ── Review ─────────────────────────────────────────────────────────────────

def _decide(trialist, outcome, team=None):
    trialist.outcome = outcome if outcome in Trialist.OUTCOME_LABELS else None
    trialist.outcome_team = (one_line(team, 60) or None) if trialist.outcome == 'offer' else None


def _review_filters(trial):
    day_id = _int(request.args.get('day'), 1, 2 ** 31 - 1)
    if day_id not in {d.id for d in trial.days}:
        day_id = None
    return {'day_id': day_id, 'matchup': request.args.get('matchup', ''),
            'outcome': request.args.get('outcome', ''), 'sort': request.args.get('sort', 'overall')}


@bp.route('/<int:trial_id>/review')
def review(trial_id):
    trial = team_row_or_404(Trial, trial_id)
    filters = _review_filters(trial)
    return render_template('trials/review.html', title='Review', trial=trial, filters=filters,
                           rows=review_rows(trial, **filters), tests=tests(trial, filters['day_id']),
                           Trialist=Trialist, args=request.args.to_dict(), notes_by=notes_by,
                           show_notes=request.args.get('view') == 'notes',
                           columns=note_columns(trial, filters['day_id']), VERDICTS=TrialNote.VERDICT_LABELS,
                           counts={k: sum(1 for t in trial.trialists if (t.outcome or 'none') == k)
                                   for k in ('offer', 'maybe', 'no', 'none')})


@bp.route('/<int:trial_id>/review/apply', methods=['POST'])
def review_apply(trial_id):
    """For the people ticked: invite them to a date, or set the same decision."""
    trial = team_row_or_404(Trial, trial_id)
    ids = set(request.form.getlist('trialist'))
    picked = [t for t in trial.trialists if str(t.id) in ids]
    action = request.form.get('action') or ''
    back = redirect(url_for('trials.review', trial_id=trial.id))
    if not picked:
        flash('Tick the people first.', 'warning')
        return back
    if action.startswith('invite:'):
        day = next((d for d in trial.days if str(d.id) == action[7:]), None)
        if day is None:
            abort(404)
        invited = [t for t in picked if t.signup_for(day.id) is None]
        for trialist in invited:
            set_answer(trialist, day, 'invited')
        db.session.commit()
        sent = 0
        if request.form.get('email') and trial.status != 'draft':
            where = f' at {day.location}' if day.location else ''
            for trialist in invited:
                sent += bool(email_page_link(
                    trialist, f"You're invited: {trial.name}, {day.label}",
                    f"You're invited to {trial.name} on {day.label} {day.times}".rstrip() + where
                    + '. Let us know on your page if you can come.'))
        flash(f'{len(invited)} invited to {day.label}'
              + (f' ({len(picked) - len(invited)} were already on it)' if len(invited) < len(picked) else '')
              + (f', {sent} emailed.' if sent else '. They\'ll see it on their page.'), 'success')
        return back
    if action.startswith('tier:'):
        for trialist in picked:
            trialist.tier = _int(action[5:], 1, 3)
        db.session.commit()
        flash(f'Tier saved for {len(picked)}.', 'success')
        return back
    outcome, _, team = action.removeprefix('decide:').partition(':')
    if not action.startswith('decide:') or outcome not in (*Trialist.OUTCOME_LABELS, 'none'):
        flash('Choose what to do with the people you ticked.', 'warning')
        return back
    for trialist in picked:
        _decide(trialist, outcome, team)
    db.session.commit()
    flash(f'Decision saved for {len(picked)}.', 'success')
    return back


@bp.route('/<int:trial_id>/release', methods=['POST'])
def release(trial_id):
    """Show trialists their own decision and feedback (or hide them again)."""
    trial = team_row_or_404(Trial, trial_id)
    if request.form.get('release') != '1':
        trial.results_released_at = None
        db.session.commit()
        flash('Results are hidden from trialists again.', 'success')
        return redirect(url_for('trials.review', trial_id=trial.id))
    if trial.status == 'draft':
        flash('Trialists can\'t see their pages while this is a draft. Open or close registration first.', 'warning')
        return redirect(url_for('trials.review', trial_id=trial.id))
    trial.results_released_at = datetime.utcnow()
    db.session.commit()
    sent = 0
    if request.form.get('email'):
        for trialist in trial.trialists:
            if trialist.outcome in ('offer', 'no'):
                sent += bool(email_page_link(trialist, f'Your result: {trial.name}',
                                             f'Thank you for coming to {trial.name}. Your result is on your page.'))
    flash('Results released' + (f' and {sent} people emailed.' if sent else
                                ': trialists see theirs on their own page.'), 'success')
    return redirect(url_for('trials.review', trial_id=trial.id))


@bp.route('/<int:trial_id>/review.csv')
def export(trial_id):
    trial = team_row_or_404(Trial, trial_id)
    filters = _review_filters(trial)
    measured, columns = tests(trial, filters['day_id']), note_columns(trial, filters['day_id'])
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow([csv_cell(h) for h in (
        ['Name', 'Shirt number', 'Match-up', 'Position', 'In the club', 'Email', 'Phone', 'Days attended', 'Assessors',
         'Overall'] + [c.name for c in trial.criteria] + [f'{a.title} ({a.result_unit})' for a in measured]
        + ['Standouts', 'Yes', 'Maybe', 'No'] + [f'{day.label}: {name}' for day, _, name in columns]
        + ['Tier', 'Decision', 'Team', 'Private note', 'Work on', 'Feedback'])])
    for r in review_rows(trial, **filters):
        t = r['trialist']
        number = lambda v: '' if v is None else round(v, 2)  # noqa: E731
        writer.writerow([csv_cell(v) for v in (
            [t.name, t.shirt, t.matchup_short, t.position_label, 'Yes' if t.in_club else '', t.email, t.phone,
             r['attended'], r['assessors'], number(r['overall'])]
            + [number(r['averages'][c.id]) for c in trial.criteria]
            + [number(r['results'].get(a.id)) for a in measured]
            + [r['standouts']] + [dict(r['verdicts']).get(k, 0) for k in ('yes', 'maybe', 'no')]
            + [notes_text(notes_by(t, day, key)) for day, key, _ in columns]
            + [t.tier, t.outcome_label, t.outcome_team, t.private_note, t.work_on, t.feedback])])
    return Response('\ufeff' + out.getvalue(), mimetype='text/csv',
                    headers={'Content-Disposition': f'attachment; filename=trial-{trial.id}-review.csv'})
