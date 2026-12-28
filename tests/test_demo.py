"""The demo team (flask seed-demo): built with a season of everything, a
"Try the demo" button that signs anyone in as its coach, every page of it
opens, and nothing the demo login does is saved."""
import re
from datetime import date, timedelta

import pytest

from app import db
from app.demo import DEMO_PASSWORD, DEMO_USERNAME, build, demo_team, demo_user, remove
from app.models.drill import SavedDrill
from app.models.game import Game
from app.models.player import Player
from app.models.playbook import Play
from app.models.session import SessionPlan
from app.models.user import User
from tests import stats_data

SKIP = re.compile(r'pdf|discord|youtube|/auth/logout|download|/export', re.I)


@pytest.fixture
def demo(app):
    # Built today: the pages work out what's next from the real date, so a
    # demo built on a fixed day runs out of upcoming games
    return build(app).id


def _next_game_card(opponent):
    """The home page's lead card (the name alone is also in past results)."""
    return f'<span class="vs">VS</span>{opponent}'


class _Client:
    """A browser: each request in its own app context, as in production."""

    def __init__(self, app):
        self.app, self.client = app, app.test_client()

    def get(self, url, **kw):
        with self.app.app_context():
            return self.client.get(url, **kw)

    def post(self, url, **kw):
        with self.app.app_context():
            return self.client.post(url, **kw)


def _demo_client(app):
    client = _Client(app)
    page = client.get('/auth/login').get_data(as_text=True)
    assert 'Try the demo' in page
    r = client.post('/auth/demo')
    assert r.status_code == 302
    return client


def test_demo_team_has_a_season_of_everything(app, demo):
    team = demo_team()
    assert team.slug == 'demo'
    assert Player.query.filter_by(team_organization_id=demo).count() == 18
    assert SessionPlan.query.filter_by(team_organization_id=demo).count() == 10
    plays = Play.query.filter_by(team_organization_id=demo).all()
    assert len(plays) == 4 and all(p.stage_count >= 2 for p in plays)
    assert SavedDrill.query.filter_by(team_organization_id=demo).count() == 8
    games = Game.query.filter_by(team_organization_id=demo).all()
    played = [g for g in games if g.our_score + g.their_score]
    assert len(played) == 6 and all(max(g.our_score, g.their_score) == 13 for g in played)
    assert len(games) == 9  # and the next tournament's schedule
    # A clip library and a film session, every clip cut from the demo video
    from app.models.clip import Clip
    from app.models.clip_playlist import ClipPlaylist
    clips = Clip.query.filter_by(team_organization_id=demo).all()
    assert len(clips) == 6 and all('1x5QW8DQFaE' in c.embed_url and c.tags and c.players for c in clips)
    playlist = ClipPlaylist.query.filter_by(team_organization_id=demo).one()
    assert len(playlist.items) == 6
    user = demo_user()
    assert user.username == DEMO_USERNAME and user.check_password(DEMO_PASSWORD)
    assert user.is_demo and user.is_guest and user.team_ids == [demo]



@pytest.mark.parametrize('today', [date(2026, 7, 1), date(2026, 11, 2), date(2026, 12, 23), date(2026, 12, 31),
                                   date(2027, 1, 1), date(2027, 1, 5), date(2027, 2, 20)])
def test_demo_built_near_new_year_is_still_one_season(app, today):
    from app.models.season import Season
    from app.models.tournament import Tournament
    from app.utils.season import ensure_seasons
    from app.utils.tournament_rsvp import eligible_players
    team = build(app, today=today, record_games=False)
    ensure_seasons(team.id)  # what the first visit does
    season = Season.query.filter_by(team_organization_id=team.id).one()
    assert season.is_current and season.contains(today) and season.roster.count() == 18
    for model, count in ((Tournament, 3), (SessionPlan, 10), (Game, 3)):
        rows = model.query.filter_by(team_organization_id=team.id).all()
        assert len(rows) == count and {r.season_id for r in rows} == {season.id}
    upcoming = Tournament.query.filter_by(team_organization_id=team.id, name='Summer Cup').one()
    assert len(eligible_players(upcoming)) == 18


def test_demo_clips_have_players_and_coaches_talking(app, demo):
    from app.models.annotation import ClipAnnotation
    from app.models.clip import Clip
    clips = Clip.query.filter_by(team_organization_id=demo).order_by(Clip.id).all()
    assert all(len(c.annotations) >= 3 for c in clips)
    notes = ClipAnnotation.query.filter_by(team_organization_id=demo).all()
    players = [n for n in notes if n.created_by.role == 'player']
    assert len(players) >= 5 and all(n.created_by.player_for(demo) for n in players)
    assert any(n.visibility == 'coaches' for n in notes)
    private = [n for n in notes if n.visibility == 'specific']
    assert private and all(n.targeted_user.role == 'player' for n in private)
    # The demo coach sees the private notes on the clip page
    page = _demo_client(app).get(f'/clips/{clips[0].id}').get_data(as_text=True)
    assert 'Ellie Brooks' in page and 'Tom, you hold the swing' in page


def test_try_the_demo_signs_in_as_the_coach_and_every_page_opens(app, demo):
    app.config['PROPAGATE_EXCEPTIONS'] = False
    client = _demo_client(app)
    home = client.get('/').get_data(as_text=True)
    assert 'Riverside Kites' in home and 'nothing you change is saved' in home
    assert _next_game_card('Harbour Hawks') in home

    play = Play.query.filter_by(team_organization_id=demo).first()
    detail = client.get(f'/playbook/plays/{play.id}')
    assert detail.status_code == 200 and b'"stages"' in detail.data
    image = client.get(play.editor_diagram.image_url)
    assert image.status_code == 200 and image.data.startswith(b'\x89PNG')

    failures = []
    rules = sorted({r.rule for r in app.url_map.iter_rules()
                    if 'GET' in r.methods and not r.rule.startswith('/static')})
    for rule in rules:
        if SKIP.search(rule):
            continue
        url = re.sub(r'<(?:int:)?\w+>', '1', rule)
        url = re.sub(r'<(?:string|path):\w+>', 'x', url)
        response = client.get(url)
        if response.status_code >= 500:
            failures.append(f'{response.status_code} {url}')
    assert not failures, '\n'.join(failures)


@pytest.mark.parametrize('today', [date(2026, 12, 23), date(2027, 1, 3)])
def test_home_shows_the_next_game_around_new_year(app, monkeypatch, today):
    # The demo's one season runs across new year, so its next game is in it.
    # (tests/test_new_year.py has the card for a game in the next season.)
    class FakeDate(date):
        @classmethod
        def today(cls):
            return today

    monkeypatch.setattr('app.utils.dashboard.date', FakeDate)
    monkeypatch.setattr('app.utils.season.date', FakeDate)
    team = build(app, today=today)
    game = Game.query.filter_by(team_organization_id=team.id, date=today + timedelta(days=24),
                                opponent='Harbour Hawks').one()
    assert game.date.year == 2027
    home = _demo_client(app).get('/').get_data(as_text=True)
    assert _next_game_card('Harbour Hawks') in home
    assert 'In 24 days' in home
    db.session.expire_all()
    assert game.season.is_current


def test_the_demo_login_cannot_change_anything(app, demo):
    client = _demo_client(app)
    session = SessionPlan.query.filter_by(team_organization_id=demo).first()
    title = session.title
    r = client.post(f'/sessions/edit/s{session.number}', data={'title': 'Hacked'})
    assert r.status_code == 302
    client.post('/auth/account', data={'email': 'me@example.com'})
    r = client.post(f'/sessions/s{session.number}/rsvp', json={'status': 'attending'})
    assert r.status_code == 403
    assert client.get('/discord/connect').status_code == 302
    assert client.get(f'/sessions/s{session.number}/generate-share-link').status_code == 302
    db.session.expire_all()
    assert db.session.get(SessionPlan, session.id).title == title
    assert db.session.get(SessionPlan, session.id).share_token is None
    assert demo_user().email is None and demo_user().check_password(DEMO_PASSWORD)


def test_no_demo_button_without_a_demo_team(app):
    client = _Client(app)
    assert b'Try the demo' not in client.get('/auth/login').data
    assert client.post('/auth/demo').status_code == 302


def test_reset_rebuilds_and_leaves_other_teams_alone(app, demo):
    other = stats_data.build_team('Thundering Herd', 'herd')
    stats_data.build_players(other, 3)
    assert remove(app)
    assert demo_team() is None and User.query.filter_by(username=DEMO_USERNAME).first() is None
    assert Player.query.filter_by(team_organization_id=other.id).count() == 3
    team = build(app, record_games=False)
    assert team.slug == 'demo' and demo_user().team_ids == [team.id]
    with pytest.raises(ValueError):
        build(app)


def test_games_record_with_csrf_protection_on(app):
    # As on the live site, where the superadmin's button builds it
    app.config['WTF_CSRF_ENABLED'] = True
    team = build(app)
    games = Game.query.filter_by(team_organization_id=team.id).all()
    assert sum(1 for g in games if g.our_score + g.their_score) == 6


def test_superadmin_sets_up_and_removes_the_demo_from_the_teams_page(app):
    from tests.test_teams import make_user
    home = stats_data.build_team('Thundering Herd', 'herd')
    boss = make_user(home, 'boss', role='admin', superadmin=True)
    coach = make_user(home, 'herdcoach', role='coach')
    assert stats_data.Client(app, coach.id, home.id).post('/teams/demo').status_code == 302
    assert demo_team() is None  # coaches can't

    client = stats_data.Client(app, boss.id, home.id)
    assert b'Set up the demo team' in client.get('/teams/').data
    client.post('/teams/demo', data={'action': 'build'})
    assert demo_team() is not None and b'Rebuild demo' in client.get('/teams/').data
    client.post('/teams/demo', data={'action': 'build'})  # rebuilt, not doubled
    assert demo_user().team_ids == [demo_team().id]
    assert Player.query.filter_by(team_organization_id=demo_team().id).count() == 18
    assert Game.query.filter_by(team_organization_id=demo_team().id).count() == 9
    client.post('/teams/demo', data={'action': 'remove'})
    assert demo_team() is None and demo_user() is None
    assert db.session.get(type(home), home.id) is not None


def test_pressing_rebuild_twice_does_it_once(app, monkeypatch):
    """The second press used to delete the team while the first was building it."""
    from tests.test_teams import make_user
    boss = make_user(stats_data.build_team('Thundering Herd', 'herd'), 'boss', role='admin', superadmin=True)
    first, second = (stats_data.Client(app, boss.id, boss.team_organization_id) for _ in range(2))
    calls, pages = [], []

    def slow_build(app):
        calls.append('build')
        if not pages:  # the second press, part-way through the first
            for action in ('build', 'remove'):
                second.post('/teams/demo', data={'action': action})
            pages.append(second.get('/teams/').get_data(as_text=True))

    monkeypatch.setattr('app.demo.build', slow_build)
    monkeypatch.setattr('app.demo.remove', lambda app: calls.append('remove'))
    first.post('/teams/demo', data={'action': 'build'})
    assert calls == ['remove', 'build'] and 'already being changed' in pages[0]

    def broken(app):
        raise RuntimeError('DELETE FROM point')
    monkeypatch.setattr('app.demo.build', broken)
    first.post('/teams/demo', data={'action': 'build'})
    page = first.get('/teams/').get_data(as_text=True)
    assert 'press the button again' in page and 'DELETE FROM' not in page
    monkeypatch.setattr('app.demo.build', lambda app: calls.append('again'))
    first.post('/teams/demo', data={'action': 'build'})  # and it isn't left locked
    assert calls[-1] == 'again'


def test_throws_saved_without_a_team_dont_stop_it_being_removed(app):
    # Throws recorded before they were stamped with their team (as on the
    # live site): deleting the team must take them too, and only them
    from app.models.throws import Throw
    other = stats_data.build_team('Thundering Herd', 'herd')
    admin = stats_data.build_admin(other, 'herdadmin')
    stats_data.record_season(app, other, admin, stats_data.build_players(other, 14),
                             games_per_tournament=1, points_per_game=2)
    team = build(app)
    assert Throw.query.filter_by(team_organization_id=team.id).count() > 0  # stamped now
    theirs = Throw.query.filter_by(team_organization_id=other.id).count()
    db.session.execute(Throw.__table__.update().values(team_organization_id=None))
    db.session.commit()
    assert remove(app)
    assert Throw.query.count() == theirs and demo_team() is None


def test_browser_csp_reports_leave_no_warning_for_the_demo(app, demo):
    # The YouTube player on a clip page makes the browser post CSP reports
    client = _demo_client(app)
    r = client.post('/csp-report', data='{"csp-report": {"violated-directive": "script-src-elem"}}',
                    content_type='application/csp-report')
    assert r.status_code == 204
    assert b'changes cannot be saved' not in client.get('/').data


def test_demo_tour_shows_a_player_with_focus_areas(app, demo):
    from app.demo import DEMO_TOUR_PLAYER
    player = Player.query.filter_by(team_organization_id=demo, name=DEMO_TOUR_PLAYER).one()
    r = _demo_client(app).get('/demo/tour/player')
    assert r.status_code == 302 and r.headers['Location'].endswith(f'/stats/player/{player.id}')


# ── Its trials ──────────────────────────────────────────────────

@pytest.fixture
def demo_trial(app):
    from app.models.trial import Trial
    team = build(app, record_games=False)
    return Trial.query.filter_by(team_organization_id=team.id).one()


@pytest.mark.parametrize('today', [date(2026, 12, 27), date(2027, 1, 2), date(2027, 1, 8)])
def test_demo_trial_has_a_date_scored_one_planned_and_one_by_invitation(app, today):
    from app.models.trial import Trial
    from app.utils.trial_games import game_problems
    from app.utils.trials import review_rows
    team = build(app, today=today, record_games=False)
    trial = Trial.query.filter_by(team_organization_id=team.id).one()
    played, coming, closed = trial.days
    assert played.date < today < coming.date < closed.date and {d.date.weekday() for d in trial.days} == {5}
    assert trial.status == 'closed' and closed.invite_only and trial.results_released_at is None
    for day in (played, coming):
        assert day.planned_minutes <= day.available_minutes
        for game in (a for a in day.activities if a.has_games):
            assert game_problems(day, game) == []
        assert {len(turn) for _, turn in day.turns(next(a for a in day.items if a.is_block))} == {3}
        # Somebody's watching every station, group, pitch and scrim team
        block, minis = (next(a for a in day.items if a.split == split and (a.is_block or a.has_games))
                        for split in ('groups' if day is played else 'matchup', 'minis'))
        watched = {(a.activity_id, a.group) for a in day.assignments}
        assert watched >= ({(s.id, 0) for s in block.stations} | {(minis.id, 1000 + n) for n in (1, 2, 3, 4)}
                           | {(None, g) for g in (*day.groups_in(block.split), *day.groups_in('teams'))})
    rows = [r for r in review_rows(trial) if r['overall']]
    assert len(rows) == 28 and all(r['assessors'] and r['results'] and r['notes'] for r in rows)
    assert rows[0]['overall'] > 4 > 3 > rows[-1]['overall']
    assert len({t.shirt for t in trial.trialists}) == len(trial.trialists) == 30
    assert all(t.email.endswith('@example.com') and t.phone.startswith('07700 900') for t in trial.trialists)
    assert {s.trialist.tier for s in closed.signups} == {1, 2}


def test_every_demo_trial_page_opens(app, demo_trial):
    client, id_ = _demo_client(app), demo_trial.id
    assert client.get('/demo/tour/trial').headers['Location'].endswith(f'/trials/{id_}/review')
    pages = [f'/trials/{id_}', f'/trials/{id_}/people', f'/trials/{id_}/review', f'/trials/{id_}/review.csv',
             f'/trials/people/{demo_trial.trialists[0].id}', f'/trials/join/{demo_trial.public_token}']
    for d in demo_trial.days:
        pages += [f'/trials/days/{d.id}{end}' for end in ('', '/groups', '/assess', '/print', '/sheets')]
    pages += [f'/trials/my/{t.access_code}' for t in demo_trial.trialists[:3]]
    pages += [f'/trials/assess/{demo_trial.assessors[0].access_code}',
              f'/trials/assess/{demo_trial.assessors[0].access_code}/days/{demo_trial.days[1].id}']
    assert {p: client.get(p).status_code for p in pages} == dict.fromkeys(pages, 200)


def test_nobody_can_change_the_demo_trial(app, demo_trial):
    from app.models.trial import TrialDrillNote, Trialist, TrialNote, TrialScore, TrialSignup
    trialist, assessor, day = demo_trial.trialists[0], demo_trial.assessors[0], demo_trial.days[1]
    demo_trial.status = 'open'  # even if someone opened registration
    db.session.commit()

    def everything():
        db.session.expire_all()
        return ([m.query.count() for m in (Trialist, TrialNote, TrialScore, TrialDrillNote)],
                sorted((s.id, s.status, s.attended) for s in TrialSignup.query),
                sorted((t.id, t.name, t.email) for t in Trialist.query))
    before = everything()
    join, mine = f'/trials/join/{demo_trial.public_token}', f'/trials/my/{trialist.access_code}'
    scoring = f'/trials/assess/{assessor.access_code}/days/{day.id}'
    mark = {'trialist': trialist.id, 'field': 'note', 'value': 'Scribble'}
    leaders_save = f'/trials/days/{day.id}/assess/save'
    for client in (_Client(app), _demo_client(app)):  # a stranger, and the demo login
        real = {'name': 'Real Person', 'email': 'real@example.org', 'days': [str(day.id)]}
        assert client.post(join, data=real).headers['Location'].endswith(join)
        assert client.post(mine, data={'day': day.id, 'answer': 'not_going'}).headers['Location'].endswith(mine)
        assert client.post(mine, data={'action': 'details', **real}).status_code == 302
        r = client.post(scoring + '/save', json=mark)
        assert r.status_code == 422 and 'demo' in r.get_json()['message']
        assert client.post(scoring + '/sheets', data={}).headers['Location'].endswith(scoring)
    r = client.post(leaders_save, json=mark)
    assert r.status_code == 422 and 'demo' in r.get_json()['message']
    assert everything() == before
    assert 'made-up trial' in _Client(app).get(join).get_data(as_text=True)


def test_a_superadmin_can_show_the_demo_trial_live(app, demo_trial):
    from app.models.trial import TrialNote
    from tests.test_teams import make_user
    boss = make_user(stats_data.build_team('Thundering Herd', 'herd'), 'boss', role='admin', superadmin=True)
    day, someone = demo_trial.days[1], demo_trial.days[1].coming[0].trialist_id
    client = stats_data.Client(app, boss.id, demo_trial.team_organization_id)
    r = client.post(f'/trials/assess/{demo_trial.assessors[0].access_code}/days/{day.id}/save',
                    json={'trialist': someone, 'field': 'note', 'value': 'Live'})
    assert r.status_code == 200 and TrialNote.query.filter_by(body='Live').count() == 1
    db.session.rollback()
    assert remove(app) and TrialNote.query.count() == 0
