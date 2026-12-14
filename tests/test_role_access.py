"""Who can do what (docs/ROLE_AUDIT.md): coaches manage clips, tags, points
and players' RSVPs; buttons a role would be refused aren't shown to it;
full per-player stats are for coaches and the player themselves."""
import pytest
from flask import url_for

from app import db
from app.models.clip import Clip, ClipTag
from app.models.game import Game
from app.models.player import Player
from app.models.point import Point
from app.models.session import SessionPlan
from app.models.user import User
from tests import stats_data


def _user(team_id, name, role, player=None):
    user = User(username=name, email=f'{name}@example.com', role=role, team_organization_id=team_id)
    user.set_password('x')
    db.session.add(user)
    db.session.commit()
    if player is not None:
        player = db.session.get(Player, player.id)
        player.user_id = user.id
        db.session.commit()
    return user


@pytest.fixture
def team(app):
    team = stats_data.build_team('Alpha', 'alpha')
    admin = stats_data.build_admin(team, 'admina', superadmin=False)
    players = stats_data.build_players(team, 14)
    stats_data.record_season(app, team, admin, players, games_per_tournament=1, points_per_game=2)
    team_id = team.id
    coach = _user(team_id, 'coachy', 'coach')
    stat_taker = _user(team_id, 'stats', 'stat_taker')
    player = _user(team_id, 'pl', 'player', players[0])
    clip = Clip(title='Huck', youtube_link='https://youtu.be/abc12345678', start_time=1, end_time=5,
                game_id=Game.query.first().id, team_organization_id=team_id)
    db.session.add_all([clip, SessionPlan(title='Practice', team_organization_id=team_id)])
    db.session.commit()
    return {
        'id': team_id, 'own': players[0].id, 'other': players[1].id, 'clip': clip.id,
        'game': Game.query.first().id,
        'point': Point.query.filter_by(game_id=Game.query.first().id).first().id,
        'session': SessionPlan.query.filter_by(title='Practice').one(),
        'coach': stats_data.Client(app, coach.id, team_id),
        'stat_taker': stats_data.Client(app, stat_taker.id, team_id),
        'player': stats_data.Client(app, player.id, team_id),
    }


def _url(app, endpoint, **kw):
    with app.test_request_context():
        return url_for(endpoint, **kw)


def test_coaches_manage_clips_tags_points_and_rsvps(app, team):
    coach = team['coach']
    ref = f"s{team['session'].number}"
    for url in ['/clips/add_clip', f"/clips/edit/{team['clip']}", '/clips/tags', '/clips/annotation-tags',
                f"/points/add/{team['game']}", f"/points/edit/{team['point']}",
                f"/points/fix_lineups/{team['point']}", f'/sessions/{ref}/admin_rsvp']:
        assert coach.get(url).status_code == 200, url

    coach.post('/clips/tags/add', data={'name': 'Break side', 'color': '#123456'})
    assert ClipTag.query.filter_by(name='Break side', team_organization_id=team['id']).count() == 1
    coach.post(f"/clips/{team['clip']}/toggle_hidden")
    assert db.session.get(Clip, team['clip']).is_hidden

    session_id = team['session'].id
    coach.post(f'/sessions/delete/{ref}')
    db.session.expire_all()
    assert db.session.get(SessionPlan, session_id) is None


def test_stat_takers_and_players_still_cannot(team):
    for who in ('stat_taker', 'player'):
        for url in ['/clips/add_clip', '/clips/tags', f"/points/add/{team['game']}"]:
            response = team[who].get(url)
            assert response.status_code == 302 and '/index' in response.headers['Location'], (who, url)


def test_player_stats_api_is_coaches_or_your_own_row(team):
    everyone = team['coach'].get('/stats/api/player-stats').get_json()
    assert len({row['id'] for row in everyone}) > 1
    mine = team['player'].get('/stats/api/player-stats').get_json()
    assert {row['id'] for row in mine} <= {team['own']}
    assert team['stat_taker'].get('/stats/api/player-stats').get_json() == []

    sankey = '/stats/api/player-connections-sankey/{}'
    assert team['player'].get(sankey.format(team['other'])).status_code == 403
    assert team['player'].get(sankey.format(team['own'])).status_code == 200
    assert team['coach'].get(sankey.format(team['other'])).status_code == 200


def test_buttons_follow_what_each_role_may_do(app, team):
    game, point = team['game'], team['point']
    add_point = _url(app, 'point.add_point', game_id=game)
    edit_point = _url(app, 'point.edit_point', point_id=point)
    record = _url(app, 'stat.record_events', point_id=point)
    add_clip = _url(app, 'clip.add_clip', game_id=game)
    gameday = _url(app, 'gameday.game_dashboard', game_id=game)
    other_stats = f'href="{_url(app, "stats_dashboard.player_stats", player_id=team["other"])}"'

    pages = {who: ''.join(team[who].get(url).get_data(as_text=True)
                          for url in [f'/points/game/{game}', f'/points/{point}', f'/clips/game/{game}',
                                      f'/games/{game}', '/stats/'])
             for who in ('player', 'stat_taker', 'coach')}

    for link in (add_point, edit_point, record, add_clip, gameday, other_stats):
        assert link not in pages['player'], link
    for link in (add_point, edit_point, add_clip, other_stats):
        assert link not in pages['stat_taker'], link
    assert record in pages['stat_taker'] and gameday in pages['stat_taker']
    for link in (add_point, edit_point, record, add_clip, gameday):
        assert link in pages['coach'], link


def test_coach_sees_buttons_for_what_they_may_do(app, team):
    coach = team['coach']
    games = coach.get('/games/').get_data(as_text=True)
    assert _url(app, 'game.edit', game_id=team['game']) in games
    assert _url(app, 'session.add_session') in coach.get('/sessions/').get_data(as_text=True)
    assert _url(app, 'session.add_drill') in coach.get('/sessions/drills').get_data(as_text=True)
    profile = coach.get(f"/team/player/{team['other']}").get_data(as_text=True)
    assert _url(app, 'team.edit_player', player_id=team['other']) in profile
    roster = coach.get('/team/').get_data(as_text=True)
    assert _url(app, 'team.delete_player', player_id=team['other']) in roster
