"""Around new year: an event dated after the current season ends goes into
the next one, which has no roster until the coach starts it. Clubs still
have to see the event and have people to pick for it.

The season's dates are set relative to today, not the clock, so both sides
of new year are covered whatever day the tests run."""
from datetime import date, timedelta

import pytest

from app import db
from app.models.game import Game
from app.models.onboarding import UserOnboarding
from app.models.player import Player
from app.models.season import Season, SeasonRoster, Squad
from app.models.session import Attendance, SessionPlan
from app.models.team_role import PlayerRole
from app.models.team_settings import TeamSettings
from app.models.tournament import Tournament
from app.models.user import User
from app.utils import event_notify
from app.utils import tournament_rsvp as rsvps
from tests import stats_data

TODAY = date.today()
SOON = TODAY + timedelta(days=10)


@pytest.fixture(params=[8, -5], ids=['late December', 'early January'])
def club(app, request):
    """The current season ends in 8 days, or ended 5 days ago and the coach
    hasn't started the new one yet. Players 1-3 of 6 are in the 1s."""
    team = stats_data.build_team()
    ends = request.param
    old = stats_data.build_season(team, ends - 364, ends, year=TODAY.year)
    new = stats_data.build_season(team, ends + 1, ends + 365, year=TODAY.year + 1, current=False)
    players = stats_data.build_players(team, 6)
    ones = Squad(name='1s', team_organization_id=team.id)
    coach = User(username='coach', email='coach@example.com', role='coach', team_organization_id=team.id)
    coach.set_password('x')
    db.session.add_all([ones, coach])
    db.session.flush()
    db.session.add(UserOnboarding(user_id=coach.id, welcomed_role='coach', completed_steps=[]))
    for p in players[:3]:
        SeasonRoster.query.filter_by(player_id=p.id).one().squad_id = ones.id
    open_cup = Tournament(name='Open Cup', start_date=SOON, team_organization_id=team.id)
    ones_cup = Tournament(name='Ones Cup', start_date=SOON, squad_id=ones.id, team_organization_id=team.id)
    db.session.add_all([open_cup, ones_cup])
    db.session.commit()
    assert {t.season_id for t in (open_cup, ones_cup)} == {new.id} and new.roster.count() == 0
    return {'app': app, 'team': team.id, 'old': old.id, 'new': new.id, 'ones': ones.id,
            'players': [p.id for p in players], 'open_cup': open_cup.id, 'ones_cup': ones_cup.id,
            'coach': stats_data.Client(app, coach.id, team.id)}


def _eligible(tournament_id):
    db.session.expire_all()
    return {p.id for p in rsvps.eligible_players(db.session.get(Tournament, tournament_id))}


def _page(club, url):
    r = club['coach'].get(url)
    assert r.status_code == 200
    return r.get_data(as_text=True)


# ── Who's in the squad list ────────────────────────────────────────────────

def test_next_seasons_tournaments_use_the_current_roster_until_it_has_one(club):
    players = club['players']
    assert _eligible(club['open_cup']) == set(players)
    assert _eligible(club['ones_cup']) == set(players[:3])
    page = _page(club, f"/tournaments/{club['ones_cup']}?tab=squad")
    names = [db.session.get(Player, pid).name for pid in players]
    assert all(n in page for n in names[:3]) and not any(n in page for n in names[3:])

    # Someone who has left isn't asked
    SeasonRoster.query.filter_by(player_id=players[0]).one().status = 'left'
    db.session.commit()
    assert _eligible(club['ones_cup']) == set(players[1:3])

    # Its own roster takes over once there is one, even with nobody in the squad
    db.session.add(SeasonRoster(team_organization_id=club['team'], season_id=club['new'], player_id=players[5]))
    db.session.commit()
    assert _eligible(club['open_cup']) == {players[5]}
    assert _eligible(club['ones_cup']) == set()


def test_a_squads_players_are_emailed_about_next_seasons_tournament(club):
    club['app'].config.update(MAIL_SERVER='smtp.example.com', MAIL_DEFAULT_SENDER='coach@example.com')
    for pid in club['players']:
        player = db.session.get(Player, pid)
        user = User(username=f'p{pid}', email=f'p{pid}@example.com', role='player', team_organization_id=club['team'])
        user.set_password('x')
        db.session.add(user)
        db.session.flush()
        player.user_id = user.id
    db.session.commit()
    assert event_notify.ask_for_availability(db.session.get(Tournament, club['ones_cup'])) == 3


def test_next_seasons_games_start_with_the_squad(club):
    club['coach'].post('/games/add', data={'opponent': 'Chevron', 'date': SOON.isoformat(), 'tournament_id': 0,
                                           'our_score': 0, 'their_score': 0, 'squad_id': str(club['ones'])})
    game = Game.query.filter_by(opponent='Chevron').one()
    assert game.season_id == club['new']
    assert set(rsvps.default_game_players(game)) == set(club['players'][:3])


# ── Finding what's on next ─────────────────────────────────────────────────

def test_whats_on_next_is_shown_across_new_year(club):
    db.session.add_all([
        Game(opponent='Chevron', date=SOON, team_organization_id=club['team']),
        SessionPlan(title='First one back', date=SOON, team_organization_id=club['team'])])
    db.session.commit()
    assert Game.query.one().season_id == club['new']

    home = _page(club, '/')
    assert '<span class="vs">VS</span>Chevron' in home  # the next-game card
    assert 'vs Chevron' in home and 'Open Cup' in home and 'First one back' in home
    assert 'Chevron' in _page(club, '/gameday/')
    # In the list itself, not only the "next five" beside it
    listed = club['coach'].get('/sessions/?q=First').get_data(as_text=True)
    assert listed.count('First one back') > _page(club, '/sessions/?q=nothing').count('First one back')

    # The season's own lists stay to the season, and say what they leave out
    page = _page(club, '/tournaments/')
    assert 'Open Cup' not in page and '2 more tournaments are in other seasons' in page
    assert 'No tournaments yet' not in page
    assert 'Open Cup' in _page(club, '/tournaments/?season=all')
    assert '1 more game is in other seasons' in _page(club, '/games/')


def test_an_earlier_season_doesnt_show_whats_next(club):
    db.session.get(Season, club['old']).is_current = False
    db.session.flush()
    db.session.get(Season, club['new']).is_current = True
    db.session.add(Game(opponent='Chevron', date=SOON, team_organization_id=club['team']))
    db.session.commit()
    assert 'Chevron' in _page(club, '/gameday/')
    assert 'Chevron' not in _page(club, f'/gameday/?season={TODAY.year}')


# ── Numbers for picking ────────────────────────────────────────────────────

def test_selection_numbers_come_from_last_season_until_the_new_one_has_some(club):
    first, second = club['players'][:2]
    db.session.add(TeamSettings(team_id=club['team'], selection_stats_enabled=True))
    old = [SessionPlan(title=f'Old {i}', date=TODAY - timedelta(days=30 + i), team_organization_id=club['team'])
           for i in range(2)]
    db.session.add_all(old)
    db.session.flush()

    def mark(session, player_id, status):
        db.session.add(Attendance(session_id=session.id, player_id=player_id, status=status,
                                  team_organization_id=club['team']))
    for session, status in zip(old, ('present', 'absent')):
        mark(session, first, 'present')
        mark(session, second, status)
    db.session.commit()
    url = f"/tournaments/{club['open_cup']}?tab=squad"
    page = _page(club, url)
    assert 'data-attendance="100"' in page and 'data-attendance="50"' in page
    assert f"from the {db.session.get(Season, club['old']).name} season" in page

    # A register in the new season, before the tournament: its own numbers now
    new = SessionPlan(title='New', date=SOON - timedelta(days=1), season_id=club['new'],
                      team_organization_id=club['team'])
    db.session.add(new)
    db.session.flush()
    mark(new, second, 'present')
    db.session.commit()
    page = _page(club, url)
    assert 'data-attendance="50"' not in page and "for this tournament's season" in page


# ── Moving on to the new season ────────────────────────────────────────────

def test_editing_one_player_next_season_keeps_everyone_elses_place(club):
    from app.utils import roles
    players = club['players']
    roles.add_starter_roles(club['team'])
    db.session.flush()
    roles.assign(SeasonRoster.query.filter_by(player_id=players[1]).one(), roles.team_roles(club['team'])[0])
    db.session.commit()
    r = club['coach'].post(f'/team/roster/{players[0]}',
                           json={'field': 'jersey', 'value': '77', 'season_id': club['new']})
    assert r.get_json()['success']
    assert _eligible(club['open_cup']) == set(players) and _eligible(club['ones_cup']) == set(players[:3])
    rows = {r.player_id: r for r in SeasonRoster.query.filter_by(season_id=club['new'])}
    assert rows[players[0]].jersey_number == 77 and rows[players[1]].jersey_number == 2
    assert PlayerRole.query.filter_by(season_roster_id=rows[players[1]].id).count() == 1
    # This season's shirt is unchanged
    assert db.session.get(Player, players[0]).jersey_number == 1

    # The start-the-season form keeps the plan, and unticking someone takes them off
    page = _page(club, f'/team/seasons/new?year={TODAY.year + 1}')
    assert f'name="jersey_{players[0]}" value="77"' in page
    season = db.session.get(Season, club['new'])
    r = club['coach'].post('/team/seasons/new', data={
        'year': season.year, 'start_date': season.start_date.isoformat(), 'end_date': season.end_date.isoformat(),
        'player_id': [str(pid) for pid in players[:5]], f'jersey_{players[0]}': '77'})
    assert r.status_code == 302
    assert _eligible(club['open_cup']) == set(players[:5])
    assert {p.id for p in Player.query.filter_by(active=True)} == set(players[:5])


def test_making_an_empty_season_current_keeps_the_roster(club):
    r = club['coach'].post(f"/team/seasons/{club['new']}/current", follow_redirects=True)
    assert 'it starts with the' in r.get_data(as_text=True)
    db.session.expire_all()
    assert db.session.get(Season, club['new']).is_current
    assert Player.query.filter_by(active=True).count() == 6
    assert _eligible(club['ones_cup']) == set(club['players'][:3])

    # A season with its own roster keeps it: only those players are active
    SeasonRoster.query.filter_by(season_id=club['old'], player_id=club['players'][5]).one().status = 'left'
    db.session.commit()
    club['coach'].post(f"/team/seasons/{club['old']}/current")
    db.session.expire_all()
    assert {p.id for p in Player.query.filter_by(active=True)} == set(club['players'][:5])
