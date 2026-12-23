"""Trials: planned, run and reviewed by leaders; trialists and guest
assessors get in with a link or code; the roster is never touched."""
import csv
import io
import re
from datetime import date, time, timedelta

import pytest

from app import db
from app.models.drill import SavedDrill
from app.models.player import Player
from app.models.season import SeasonRoster
from app.models.team_settings import TeamSettings
from app.models.trial import (Trial, TrialActivity, TrialAssessor, TrialDay, Trialist, TrialNote, TrialResult,
                              TrialScore, TrialSignup)
from app.models.user import User
from tests import stats_data
from tests.test_teams import make_user

SOON = date.today() + timedelta(days=30)


class Anon(stats_data.Client):
    def __init__(self, app):
        self.app, self.client = app, app.test_client()


def html(response, status=200):
    assert response.status_code == status, response.status_code
    return response.get_data(as_text=True)


@pytest.fixture
def club(app, team):
    """Two open dates and a closed one, as posted."""
    db.session.add(TeamSettings(team_id=team.id, primary_color='#123456'))
    users = {role: make_user(team, f'tr-{role}', role) for role in ('captain', 'coach', 'player', 'stat_taker')}
    stats_data.build_players(team, 2)
    drill = SavedDrill(title='3v3 box', description='Tight space', team_organization_id=team.id)
    db.session.add(drill)
    db.session.commit()
    ids = {'team': team.id, 'drill': drill.id, **{k: u.id for k, u in users.items()}}
    c = {k: stats_data.Client(app, ids[k], ids['team']) for k in users}
    r = c['captain'].post('/trials/new', data={'name': 'Trials 2027', 'teams': 'Herd 1, Herd 2',
                                               'contact_email': 'captains@example.com'})
    trial_id = int(re.search(r'/trials/(\d+)/', r.location).group(1))
    for n, closed in enumerate((False, False, True)):
        data = {'date': (SOON + timedelta(days=7 * n)).isoformat(), 'start_time': '10:00', 'end_time': '13:00',
                'location': 'Battersea Park', 'info': f'Day {n + 1} info'}
        if closed:
            data['invite_only'] = 'on'
        c['captain'].post(f'/trials/{trial_id}/days/new', data=data)
    days = [d.id for d in db.session.get(Trial, trial_id).days]
    return {**ids, 'c': c, 'trial': trial_id, 'days': days, 'anon': Anon(app)}


def open_up(club, status='open'):
    club['c']['captain'].post(f"/trials/{club['trial']}/status", data={'status': status})
    return db.session.get(Trial, club['trial']).public_token


def register(club, name, days, **extra):
    token = db.session.get(Trial, club['trial']).public_token
    r = club['anon'].post(f'/trials/join/{token}', data={
        'name': name, 'email': f'{name.split()[0].lower()}@example.com', 'days': days, **extra})
    t = Trialist.query.filter_by(name=name).first()
    return r, (t.id, t.access_code) if t else None


def assessor(club, name='Guest Gail'):
    club['c']['coach'].post(f"/trials/{club['trial']}/assessors", data={'name': name})
    a = TrialAssessor.query.filter_by(name=name).one()
    return a.id, a.access_code


def test_only_leaders_and_only_when_switched_on(app, club):
    url = f"/trials/{club['trial']}"
    for role in ('captain', 'coach'):
        assert 'Trials 2027' in html(club['c'][role].get('/trials/'))
        assert 'href="/trials/"' in html(club['c'][role].get('/team/'))
    for role in ('player', 'stat_taker'):
        assert club['c'][role].get(url).status_code == 404
        assert 'href="/trials/"' not in html(club['c'][role].get('/team/'))
    assert '/auth/login' in club['anon'].get(url).location

    token = open_up(club)
    assert club['anon'].get(f'/trials/join/{token}').status_code == 200
    TeamSettings.query.filter_by(team_id=club['team']).one().trials_enabled = False
    db.session.commit()
    assert club['c']['captain'].get(url).status_code == 404
    assert club['anon'].get(f'/trials/join/{token}').status_code == 404


def test_registering_needs_no_account_and_leaves_the_roster_alone(app, club):
    before = Player.query.count(), SeasonRoster.query.count(), User.query.count()
    token = db.session.get(Trial, club['trial']).public_token
    assert club['anon'].get(f'/trials/join/{token}').status_code == 404  # still a draft
    open_up(club)
    page = html(club['anon'].get(f'/trials/join/{token}'))
    assert 'Battersea Park' in page and 'Closed trial, invite only' in page and '#123456' in page
    assert 'Day 3 info' not in page
    assert f'value="{club["days"][2]}"' not in page  # the closed one can't be picked

    r, _ = register(club, 'Sam Open', club['days'])  # tries for all three anyway
    sam = Trialist.query.one()
    assert sam.access_code in r.location
    assert {s.day_id for s in sam.signups} == set(club['days'][:2])
    assert (Player.query.count(), SeasonRoster.query.count(), User.query.count()) == before

    # Twice with one email: not a second person, and no way into the first's page
    r = club['anon'].post(f'/trials/join/{token}', data={'name': 'Not Sam', 'email': 'SAM@example.com ',
                                                         'days': club['days'][:1]})
    assert Trialist.query.count() == 1 and sam.access_code not in r.location
    for bad in ({'name': 'X', 'days': club['days'][:1]}, {'name': 'X', 'email': 'x@example.com'},
                {'name': 'Bot', 'email': 'b@example.com', 'days': club['days'][:1], 'website': 'spam'}):
        club['anon'].post(f'/trials/join/{token}', data=bad)
    assert Trialist.query.count() == 1
    open_up(club, 'closed')
    register(club, 'Late Lee', club['days'][:1])
    assert Trialist.query.count() == 1


def test_trialists_page_answers_and_closed_trial(app, club):
    open_up(club)
    _, (sam, code) = register(club, 'Sam Open', club['days'][:1])
    anon, my = club['anon'], f'/trials/my/{code}'
    r = anon.post('/trials/code', data={'code': f' {code[:4].lower()}-{code[4:].lower()} '})
    assert r.location.endswith(my)
    page = anon.get(my)
    assert page.headers['X-Robots-Tag'] == 'noindex'
    assert "You&#39;re invited" not in html(page) and "You're invited" not in html(page)
    assert anon.get('/trials/my/WRONGCOD').status_code == 404

    closed = club['days'][2]
    assert anon.post(my, data={'day': closed, 'answer': 'going'}).status_code == 404
    club['c']['captain'].post(f"/trials/{club['trial']}/review/apply",
                              data={'trialist': [sam], 'action': f'invite:{closed}'})
    assert "You're invited!" in html(anon.get(my))
    anon.post(my, data={'day': closed, 'answer': 'going'})
    anon.post(my, data={'day': club['days'][0], 'answer': 'not_going'})
    assert {s.day_id: s.status for s in TrialSignup.query.all()} == {
        closed: 'going', club['days'][0]: 'not_going'}

    # The run sheet shows only when the leaders say so, without what they're looking for
    day = db.session.get(TrialDay, closed)
    day.activities.append(TrialActivity(team_organization_id=club['team'], title='Endzone reps', kind='drill',
                                        look_for='SECRET look'))
    db.session.commit()
    assert 'Endzone reps' not in html(anon.get(my))
    db.session.get(TrialDay, closed).show_plan = True
    db.session.commit()
    page = html(anon.get(my))
    assert 'Endzone reps' in page and 'SECRET look' not in page


def test_run_sheet_from_drills(app, club):
    c, day = club['c']['coach'], club['days'][0]
    c.post(f'/trials/days/{day}/activities', data={'kind': 'warmup', 'title': 'Warm-up', 'minutes': '20'})
    c.post(f'/trials/days/{day}/activities', data={'drill': club['drill'], 'minutes': '25', 'look_for': 'Resets'})
    c.post(f'/trials/days/{day}/activities', data={'kind': 'test', 'title': '10 m sprint', 'result_unit': 's',
                                                   'lower_is_better': 'on'})
    sheet = db.session.get(TrialDay, day).run_sheet
    assert [(at, a.title) for at, a in sheet] == [(time(10, 0), 'Warm-up'), (time(10, 20), '3v3 box'),
                                                  (time(10, 45), '10 m sprint')]
    c.post(f'/trials/activities/{sheet[2][1].id}', data={'action': 'up'})
    assert [a.title for a in db.session.get(TrialDay, day).activities] == ['Warm-up', '10 m sprint', '3v3 box']
    c.post(f"/trials/days/{club['days'][1]}/copy-plan", data={'from': day})
    copied = db.session.get(TrialDay, club['days'][1]).activities
    assert [a.saved_drill_id for a in copied] == [None, None, club['drill']]
    assert '3v3 box' in html(c.get(f'/trials/days/{day}'))


def test_guest_assessor_scores_but_sees_nothing_private(app, club):
    open_up(club)
    _, (sam, _) = register(club, 'Sam Open', club['days'][:1], phone='07700 900123', needs='Bad knee',
                           emergency_contact='Mum 999', matchup='female')
    _, (kit, _) = register(club, 'Kit Other', club['days'][1:2])
    day = club['days'][0]
    club['c']['coach'].post(f'/trials/days/{day}/activities',
                            data={'kind': 'test', 'title': 'Sprint', 'result_unit': 's'})
    test_id, crit = TrialActivity.query.one().id, db.session.get(Trial, club['trial']).criteria[0].id
    aid, code = assessor(club)
    anon, base = club['anon'], f'/trials/assess/{code}'
    assert anon.post('/trials/code', data={'code': code}).location.endswith(base)
    assert 'Guest Gail' in html(anon.get(base))

    # A captain has already scored; the guest doesn't see it
    club['c']['captain'].post(f'/trials/days/{day}/assess/save',
                              json={'trialist': sam, 'field': 'note', 'value': 'captain thinks'})
    page = html(anon.get(f'{base}/days/{day}'))
    assert 'Sam Open' in page and 'FMP' in page and 'Kit Other' not in page
    for secret in ('sam@example.com', '07700', 'Bad knee', 'Mum 999', 'captain thinks'):
        assert secret not in page

    save = f'{base}/days/{day}/save'
    ok = lambda **d: anon.post(save, json={'trialist': sam, **d}).status_code  # noqa: E731
    assert ok(field='score', id=crit, value=3) == ok(field='score', id=crit, value=4) == 200
    assert ok(field='note', value='Great reset') == ok(field='standout', value=True) == 200
    assert ok(field='result', id=test_id, value='1,92') == 200
    row = TrialScore.query.one()
    assert (row.score, row.author_key, row.author_name) == (4, f'a{aid}', 'Guest Gail')
    assert TrialResult.query.one().value == 1.92
    assert TrialNote.query.filter_by(author_key=f'a{aid}').one().standout
    for bad in (dict(field='score', id=crit, value=6), dict(field='score', id=crit, value=True),
                dict(field='score', id=99999, value=3), dict(field='result', id=test_id, value='nan'),
                dict(field='outcome', value='offer')):
        assert ok(**bad) == 422, bad
    assert anon.post(save, json={'trialist': kit, 'field': 'note', 'value': 'x'}).status_code == 422
    assert anon.post(save, json=[1]).status_code == 422
    assert ok(field='score', id=crit, value=None) == 200 and TrialScore.query.count() == 0

    # Their code opens nothing else, and stops when removed or finished
    assert '/auth/login' in anon.get(f"/trials/{club['trial']}/review").location
    open_up(club, 'finished')
    assert anon.get(base).status_code == 404
    open_up(club, 'closed')
    club['c']['captain'].post(f'/trials/assessors/{aid}/access', data={'active': '0'})
    assert anon.get(base).status_code == 404 and ok(field='note', value='late') == 404
    assert TrialNote.query.filter_by(author_key=f'a{aid}').one().body == 'Great reset'


def test_day_register_bibs_and_even_groups(app, club):
    c, day = club['c']['coach'], club['days'][0]
    lines = '\n'.join(f'Person {n:02d}\tp{n}@example.com\t07700 90012{n % 10}' for n in range(12))
    c.post(f"/trials/{club['trial']}/people/add", data={'people': 'Name\tEmail\tPhone\n' + lines, 'days': [day]})
    assert Trialist.query.count() == 12 and Trialist.query.first().phone
    for n, t in enumerate(Trialist.query.all()):
        t.matchup = 'female' if n < 4 else 'male'
    db.session.commit()
    # The same people pasted again aren't added twice, only put on the new date
    c.post(f"/trials/{club['trial']}/people/add", data={'people': lines, 'days': [club['days'][2]]})
    assert Trialist.query.count() == 12
    assert TrialSignup.query.filter_by(day_id=club['days'][2], status='invited').count() == 12

    ids = [s.id for s in TrialSignup.query.filter_by(day_id=day).order_by(TrialSignup.id)]
    for i in ids[:8]:
        c.post(f'/trials/signups/{i}/check-in', data={'attended': '1'})
    c.post(f'/trials/days/{day}/bibs')
    c.post(f'/trials/days/{day}/groups', data={'count': '2'})
    here = TrialSignup.query.filter_by(day_id=day, attended=True).all()
    assert sorted(s.trialist.bib for s in here) == list(range(1, 9))
    for g in (1, 2):
        assert sorted(s.trialist.matchup for s in here if s.group == g) == ['female'] * 2 + ['male'] * 2
    assert not any(s.group for s in TrialSignup.query.filter_by(day_id=day, attended=False))


def test_review_decide_and_release(app, club):
    open_up(club)
    day, cap = club['days'][0], club['c']['captain']
    _, (sam, sam_code) = register(club, 'Sam Open', [day])
    _, (kit, kit_code) = register(club, 'Kit Other', [day])
    _, (max_, max_code) = register(club, '=cmd() Max', [day])
    crits = [c.id for c in db.session.get(Trial, club['trial']).criteria]
    score = lambda who, t, c, v: club['c'][who].post(  # noqa: E731
        f'/trials/days/{day}/assess/save', json={'trialist': t, 'field': 'score', 'id': c, 'value': v})
    score('captain', sam, crits[0], 5), score('coach', sam, crits[0], 4), score('coach', sam, crits[1], 3)
    score('coach', kit, crits[0], 5)
    page = html(cap.get(f"/trials/{club['trial']}/review"))
    assert page.index('Kit Other') < page.index('Sam Open') < page.index('=cmd() Max')
    assert '4.5' in page and '3.8' in page  # (4.5 + 3) / 2
    assert 'tr-captain' in html(cap.get(f'/trials/people/{sam}'))

    apply = f"/trials/{club['trial']}/review/apply"
    cap.post(apply, data={'trialist': [sam], 'action': 'decide:offer:Herd 1'})
    cap.post(apply, data={'trialist': [max_], 'action': 'decide:maybe'})
    cap.post(f'/trials/people/{kit}', data={'action': 'decision', 'outcome': 'no', 'private_note': 'PRIVATE',
                                            'feedback': 'Work on breaks'})
    my = lambda code: html(club['anon'].get(f'/trials/my/{code}'))  # noqa: E731
    assert 'Your result' not in my(sam_code) and 'Work on breaks' not in my(kit_code)
    cap.post(f"/trials/{club['trial']}/release", data={'release': '1'})
    assert 'Herd 1' in my(sam_code)
    assert 'Work on breaks' in my(kit_code) and 'PRIVATE' not in my(kit_code)
    assert 'Your result' not in my(max_code)

    rows = list(csv.reader(io.StringIO(cap.get(f"/trials/{club['trial']}/review.csv").get_data(as_text=True))))
    assert rows[1][0] == 'Kit Other' and rows[3][0] == "'=cmd() Max"
    assert Player.query.count() == 2


def test_criteria_with_scores_are_kept(app, club):
    open_up(club)
    _, (sam, _) = register(club, 'Sam Open', club['days'][:1])
    crits = [c.id for c in db.session.get(Trial, club['trial']).criteria]
    club['c']['coach'].post(f"/trials/days/{club['days'][0]}/assess/save",
                            json={'trialist': sam, 'field': 'score', 'id': crits[0], 'value': 5})
    edit = f"/trials/{club['trial']}/edit"
    club['c']['coach'].post(edit, data={'name': 'T', f'name_{crits[0]}': ''})
    assert TrialScore.query.count() == 1 and db.session.get(Trial, club['trial']).name == 'Trials 2027'
    club['c']['coach'].post(edit, data={'name': 'Trials 27', f'name_{crits[0]}': 'Throws', f'name_{crits[1]}': '',
                                        'new_name_0': 'Marking'})
    names = [c.name for c in db.session.get(Trial, club['trial']).criteria]
    assert names[0] == 'Throws' and 'Cutting' not in names and names[-1] == 'Marking'


def test_other_clubs_see_nothing(app, club):
    open_up(club)
    _, (sam, _) = register(club, 'Sam Open', club['days'][:1])
    aid, _ = assessor(club)
    other = stats_data.build_team('Rivals', 'rivals')
    spy = stats_data.Client(app, make_user(other, 'spy', 'captain').id, other.id)
    day, trial = club['days'][0], club['trial']
    for url in (f'/trials/{trial}', f'/trials/{trial}/people', f'/trials/{trial}/review', f'/trials/{trial}/review.csv',
                f'/trials/days/{day}', f'/trials/days/{day}/assess', f'/trials/people/{sam}'):
        assert spy.get(url).status_code == 404, url
    for url in (f'/trials/{trial}/delete', f'/trials/people/{sam}/delete', f'/trials/assessors/{aid}/access',
                f'/trials/days/{day}/assess/save', f'/trials/days/{day}/delete'):
        assert spy.post(url, json={}).status_code == 404, url
    assert 'Trials 2027' not in html(spy.get('/trials/'))


def test_emails_deleting_and_the_team_download(app, club):
    app.config.update(MAIL_SERVER='smtp.example.com', MAIL_DEFAULT_SENDER='club@example.com')
    open_up(club)
    _, (sam, code) = register(club, 'Sam Open', club['days'][:1])
    sent = app.extensions['sent_emails']
    assert sent[-1]['To'] == 'sam@example.com' and code in sent[-1].get_content()
    register(club, 'Sam Again', club['days'][:1], email='sam@example.com')
    assert len(sent) == 2 and Trialist.query.count() == 1  # their link again, to their own inbox
    club['c']['captain'].post(f"/trials/{club['trial']}/review/apply",
                              data={'trialist': [sam], 'action': f"invite:{club['days'][2]}", 'email': 'on'})
    assert 'invited' in sent[-1]['Subject']

    assessor(club)
    from app.utils.team_data import delete_team_data, team_tables
    tables = team_tables(club['team'])
    assert 'access_code' not in tables['trialist'][0] and 'access_code' not in tables['trial_assessor'][0]

    club['c']['coach'].post(f"/trials/days/{club['days'][0]}/assess/save",
                            json={'trialist': sam, 'field': 'note', 'value': 'hello'})
    club['c']['captain'].post(f'/trials/people/{sam}/delete')
    assert TrialNote.query.count() == TrialSignup.query.count() == 0
    register(club, 'Kit Other', club['days'][:1])
    delete_team_data(club['team'])
    db.session.commit()
    assert Trial.query.count() == Trialist.query.count() == TrialDay.query.count() == 0


def test_every_page_renders(app, club):
    open_up(club)
    _, (sam, code) = register(club, 'Sam Open', club['days'][:1])
    _, acode = assessor(club)
    c = club['c']['captain']
    for url in ('/trials/new', f"/trials/{club['trial']}", f"/trials/{club['trial']}/edit",
                f"/trials/{club['trial']}/days/new", f"/trials/days/{club['days'][0]}/edit",
                f"/trials/days/{club['days'][0]}/assess", f"/trials/{club['trial']}/people", f'/trials/people/{sam}',
                f'/trials/my/{code}', f'/trials/assess/{acode}', '/trials/code'):
        html(c.get(url))
    c.post(f"/trials/{club['trial']}/delete")
    assert Trial.query.count() == TrialScore.query.count() == 0
