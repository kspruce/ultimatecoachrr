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
