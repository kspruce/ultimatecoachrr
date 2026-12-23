"""The home page: what's next, what needs the player's answer, the coach's
"Needs attention" list, and the season, all from app/utils/dashboard.py."""
from datetime import date, time, timedelta

import pytest

from app import db
from app.models.clip import Clip
from app.models.clip_playlist import ClipPlaylist, ClipPlaylistItem
from app.models.game import Game
from app.models.game_player import GamePlayer
from app.models.onboarding import UserOnboarding
from app.models.session import Attendance, SessionPlan, SessionRSVP
from app.models.theory import TheorySection, TheoryTopic
from app.models.tournament import Tournament
from app.models.tournament_rsvp import TournamentRSVP
from app.models.user import User
from app.utils.season import ensure_seasons
from tests import stats_data
from tests.urls import session_path

TODAY = date.today()


def _user(team, username, role, player=None):
    user = User(username=username, email=f'{username}@example.com', role=role,
                is_admin_flag=role == 'admin', team_organization_id=team.id)
    user.set_password('x')
    db.session.add(user)
    db.session.flush()
    db.session.add(UserOnboarding(user_id=user.id, welcomed_role=role, completed_steps=[]))
    if player is not None:
        player.user_id = user.id
    db.session.commit()
    return user


@pytest.fixture
def club(app):
    team = stats_data.build_team()
    stats_data.build_season(team)
    players = stats_data.build_players(team, 4)  # onto its roster
    coach = _user(team, 'coach', 'coach')
    player_user = _user(team, 'sam', 'player', players[0])
    tournament = Tournament(name='Nationals', start_date=TODAY + timedelta(days=9),
                            end_date=TODAY + timedelta(days=10), location='Bristol',
                            rsvp_deadline=TODAY + timedelta(days=5), team_organization_id=team.id)
    session = SessionPlan(title='Zone offence', date=TODAY + timedelta(days=2), start_time=time(19, 30),
                          location='Sportpark', team_organization_id=team.id)
    db.session.add_all([tournament, session])
    db.session.commit()
    return {
        'app': app, 'team': team.id, 'tournament': tournament.id, 'session': session.id,
        'players': [p.id for p in players],
        'coach': stats_data.Client(app, coach.id, team.id),
        'player': stats_data.Client(app, player_user.id, team.id),
    }


def _page(client):
    r = client.get('/')
    assert r.status_code == 200
    return r.get_data(as_text=True)


def test_player_sees_what_needs_their_answer(club):
    page = _page(club['player'])
    assert '2 things need you' in page
    assert f'data-row="session-{club["session"]}"' in page and f'data-row="tournament-{club["tournament"]}"' in page
    # The session card has the big buttons, the list has chips for both
    assert page.count(f'data-type="session" data-id="{club["session"]}"') == 2
    assert 'Reply by' in page or 'reply by' in page


def test_answering_on_the_home_page_saves_and_clears_it(club):
    c = club['player']
    r = c.post('/api/rsvp', json={'type': 'session', 'id': club['session'], 'status': 'attending'})
    assert r.get_json()['success']
    assert SessionRSVP.query.filter_by(session_id=club['session'], player_id=club['players'][0]).one().status == 'attending'
    page = _page(c)
    assert '1 thing needs you' in page
    assert f'class="ev needs" data-row="session-{club["session"]}"' not in page


def test_picked_player_sees_their_games(club):
    t = db.session.get(Tournament, club['tournament'])
    pid = club['players'][0]
    db.session.add(TournamentRSVP(tournament_id=t.id, player_id=pid, status='attending', selection='picked',
                                  team_organization_id=club['team']))
    game = Game(opponent='Clapham', date=t.start_date, start_time=time(9, 0), field='Field 3',
                tournament_id=t.id, our_score=0, their_score=0, team_organization_id=club['team'])
    db.session.add(game)
    db.session.flush()
    db.session.add(GamePlayer(game_id=game.id, player_id=pid, team_organization_id=club['team']))
    db.session.commit()

    # Not until the coach publishes the squad
    assert "You're picked" not in _page(club['player'])
    t = db.session.get(Tournament, club['tournament'])
    t.selection_published = True
    db.session.commit()
    page = _page(club['player'])
    assert "You're picked" in page and '09:00' in page and 'Field 3' in page and 'Clapham' in page


def test_coach_gets_needs_attention(club):
    t = db.session.get(Tournament, club['tournament'])
    game = Game(opponent='Hucks', date=t.start_date, tournament_id=t.id, our_score=0, their_score=0,
                team_organization_id=club['team'])
    db.session.add(game)
    db.session.commit()
    page = _page(club['coach'])
    assert 'Needs attention' in page and 'To read &amp; watch' not in page
    assert "4 haven&#39;t replied for Nationals" in page
    assert f'/tournaments/{t.id}/nudge' in page
    assert 'Squad for Nationals not published' in page
    assert '1 game at Nationals has no players' in page
    assert session_path(club["session"], '/nudge') in page


def test_coach_sees_everything_is_done(club):
    db.session.delete(db.session.get(Tournament, club['tournament']))
    db.session.delete(db.session.get(SessionPlan, club['session']))
    db.session.commit()
    # Everyone has an account, so there's no sign-up to chase either
    from app.models.player import Player
    from app.models.team_organization import TeamOrganization
    team = db.session.get(TeamOrganization, club['team'])
    for i, pid in enumerate(club['players'][1:]):
        _user(team, f'p{i}', 'player', db.session.get(Player, pid))
    page = _page(club['coach'])
    assert "You're all caught up" in page and 'needs you' not in page


def test_to_read_and_watch_lists_new_theory_and_playlists(club):
    section = TheorySection(name='Defence', slug='defence', team_organization_id=club['team'])
    db.session.add(section)
    db.session.flush()
    db.session.add(TheoryTopic(section_id=section.id, name='Zone: the cup', team_organization_id=club['team']))
    clip = Clip(title='Their zone', team_organization_id=club['team'])
    playlist = ClipPlaylist(title='Hammers film', team_organization_id=club['team'])
    db.session.add_all([clip, playlist])
    db.session.flush()
    db.session.add(ClipPlaylistItem(playlist_id=playlist.id, clip_id=clip.id, team_organization_id=club['team']))
    db.session.commit()
    page = _page(club['player'])
    assert 'Zone: the cup' in page and 'Hammers film' in page and 'Playlist · 1 clip' in page
    # Another team's topic never shows
    other = stats_data.build_team('Other', 'other')
    other_section = TheorySection(name='Secret', slug='secret', team_organization_id=other.id)
    db.session.add(other_section)
    db.session.flush()
    db.session.add(TheoryTopic(section_id=other_section.id, name='Their playbook', team_organization_id=other.id))
    db.session.commit()
    assert 'Their playbook' not in _page(club['player'])


def test_my_numbers_and_season(club):
    pid = club['players'][0]
    past = SessionPlan(title='Last week', date=TODAY - timedelta(days=7), team_organization_id=club['team'])
    missed = SessionPlan(title='Two weeks ago', date=TODAY - timedelta(days=14), team_organization_id=club['team'])
    db.session.add_all([past, missed])
    db.session.flush()
    db.session.add_all([
        Attendance(session_id=past.id, player_id=pid, status='present', team_organization_id=club['team']),
        Attendance(session_id=missed.id, player_id=club['players'][1], status='present', team_organization_id=club['team']),
    ])
    game = Game(opponent='Freespeed', date=TODAY - timedelta(days=3), our_score=15, their_score=11,
                team_organization_id=club['team'])
    db.session.add(game)
    db.session.flush()
    db.session.add(GamePlayer(game_id=game.id, player_id=pid, team_organization_id=club['team']))
    db.session.commit()
    ensure_seasons(club['team'])
    page = _page(club['player'])
    assert '50%' in page  # one of the two sessions where attendance was taken
    assert '1</b><span>Game played' in page
    assert 'W 15–11' in page and '1–0' in page


def test_other_teams_events_stay_off_the_page(club):
    other = stats_data.build_team('Other', 'other')
    db.session.add(Tournament(name='Their Cup', start_date=TODAY + timedelta(days=3), team_organization_id=other.id))
    db.session.add(SessionPlan(title='Their practice', date=TODAY + timedelta(days=1), team_organization_id=other.id))
    db.session.commit()
    for c in (club['player'], club['coach']):
        page = _page(c)
        assert 'Their Cup' not in page and 'Their practice' not in page


def test_other_squads_open_sessions_are_offered_not_asked(club):
    from app.models.schedule import TrainingSchedule
    from app.models.season import SeasonRoster, Squad
    team_id = club['team']
    ones, twos = Squad(name='1s', team_organization_id=team_id), Squad(name='2s', team_organization_id=team_id)
    db.session.add_all([ones, twos])
    db.session.flush()
    SeasonRoster.query.filter_by(player_id=club['players'][0]).update({'squad_id': ones.id})
    schedule = TrainingSchedule(name='2s Tuesdays', weekday=1, start_date=TODAY, others_welcome=True,
                                team_organization_id=team_id)
    db.session.add(schedule)
    db.session.flush()
    schedule.squads.append(twos)
    open_session = SessionPlan(title='2s open training', date=TODAY + timedelta(days=3), schedule_id=schedule.id,
                               team_organization_id=team_id)
    db.session.add(open_session)
    db.session.flush()
    open_session.squads.append(twos)
    db.session.delete(db.session.get(SessionPlan, club['session']))
    db.session.commit()
    page = _page(club['player'])
    assert '2s open training' in page and f'data-type="session" data-id="{open_session.id}"' in page
    assert f'class="ev needs" data-row="session-{open_session.id}"' not in page
    assert '1 thing needs you' in page  # just the tournament


def test_coach_is_reminded_what_is_left_after_the_event(club):
    from app.models.feedback import FeedbackReply, PlayerFeedback
    from app.models.leadership import LeadershipPost
    from app.models.session import SessionComponent
    from app.models.team_settings import TeamSettings
    team, coach = club['team'], User.query.filter_by(username='coach').first()
    asker = User.query.filter_by(username='sam').first()
    # A team that takes attendance and writes plans
    old = SessionPlan(title='Last month', date=TODAY - timedelta(days=30), team_organization_id=team)
    missed = SessionPlan(title='Tuesday throwing', date=TODAY - timedelta(days=2), team_organization_id=team)
    called_off = SessionPlan(title='Rained off', date=TODAY - timedelta(days=3), status='cancelled',
                             team_organization_id=team)
    db.session.add_all([old, missed, called_off])
    db.session.flush()
    db.session.add(Attendance(session_id=old.id, player_id=club['players'][0], status='present',
                              team_organization_id=team))
    db.session.add(SessionComponent(session_id=old.id, title='Warm-up', order=1, component_type='warm_up'))
    db.session.add(Game(opponent='Chevron', date=TODAY - timedelta(days=1), our_score=0, their_score=0,
                        team_organization_id=team))
    note = PlayerFeedback(player_id=club['players'][0], coach_id=coach.id, content='Nice marks', shared=True)
    db.session.add(note)
    db.session.flush()
    db.session.add(FeedbackReply(feedback_id=note.id, user_id=asker.id, from_player=True, content='Thanks'))
    settings = TeamSettings.query.filter_by(team_id=team).first() or TeamSettings(team_id=team)
    settings.leadership_handbook_enabled = True
    db.session.add(settings)
    db.session.add(LeadershipPost(team_organization_id=team, author_id=asker.id, kind='question',
                                  title='Where do I stand in a zone?', from_player=True))
    db.session.commit()

    page = _page(club['coach'])
    assert 'No score yet for vs Chevron' in page
    assert 'Attendance not taken for Tuesday throwing' in page
    assert 'Rained off' not in page and 'Attendance not taken for Last month' not in page
    assert 'No plan yet for Zone offence' in page
    assert '1 reply from players to read' in page
    assert 'sam asked: Where do I stand in a zone?' in page
    # Players never see the coaches' list
    assert 'No score yet' not in _page(club['player'])


def test_teams_that_skip_attendance_and_plans_are_not_nagged(club):
    db.session.add(SessionPlan(title='Tuesday throwing', date=TODAY - timedelta(days=2),
                               team_organization_id=club['team']))
    db.session.commit()
    page = _page(club['coach'])
    assert 'Attendance not taken' not in page and 'No plan yet' not in page


def test_game_debrief_is_saved_and_comes_back_when_planning(club):
    from app.models.session import SessionComponent
    team = club['team']
    played = Game(opponent='Chevron', date=TODAY - timedelta(days=2), our_score=13, their_score=15,
                  team_organization_id=team)
    earlier = Game(opponent='Clapham', date=TODAY - timedelta(days=3), our_score=15, their_score=9,
                   team_organization_id=team)
    upcoming = Game(opponent='Hucks', date=TODAY + timedelta(days=3), our_score=0, their_score=0,
                    team_organization_id=team)
    db.session.add_all([played, earlier, upcoming])
    db.session.commit()
    played_id, upcoming_id = played.id, upcoming.id

    # A team that has never written one isn't chased for it
    assert 'No debrief yet' not in _page(club['coach'])
    page = club['coach'].get(f'/games/{played_id}').get_data(as_text=True)
    assert 'id="debrief"' in page and 'id="prepare"' not in page
    assert 'id="debrief"' not in club['player'].get(f'/games/{played_id}').get_data(as_text=True)
    # Before a game the coach gets the checklist instead
    page = club['coach'].get(f'/games/{upcoming_id}').get_data(as_text=True)
    assert 'id="prepare"' in page and 'Nobody is down to play yet' in page and 'id="debrief"' not in page

    r = club['coach'].post(f'/games/{played_id}/debrief', data={
        'debrief_worked': 'Zone D', 'debrief_improve': 'Red zone', 'debrief_train': 'End-zone sets'})
    assert r.status_code == 302
    db.session.expire_all()
    assert db.session.get(Game, played_id).debrief_train == 'End-zone sets'
    assert club['player'].post(f'/games/{played_id}/debrief', data={'debrief_worked': 'x'}).status_code == 302
    db.session.expire_all()
    assert db.session.get(Game, played_id).debrief_worked == 'Zone D'

    assert 'End-zone sets' in club['coach'].get(session_path(club["session"], '/plan')).get_data(as_text=True)
    home = _page(club['coach'])
    assert 'No debrief yet for vs Clapham' in home
    # A game outside a tournament shows in Coming up
    assert 'vs Hucks' in home
