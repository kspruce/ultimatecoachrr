"""Hardening checks: role checks on writes, team isolation in dropdowns,
escaping of text people type, and the response headers/cookies."""
import pytest

from app import db
from app.models.game import Game
from app.models.player import Player
from app.models.point import Point
from app.models.session import Attendance, SessionPlan, SessionRSVP
from app.models.tournament import Tournament
from app.models.user import User
from tests import stats_data
from tests.urls import session_path

XSS = '<img src=x onerror=alert(1)>'


@pytest.fixture
def season(app):
    team = stats_data.build_team('Alpha', 'alpha')
    admin = stats_data.build_admin(team, 'admina', superadmin=False)
    players = stats_data.build_players(team, 14)
    coach = stats_data.record_season(app, team, admin, players, games_per_tournament=1,
                                     points_per_game=2)
    user = User(username='pl', email='pl@example.com', role='player',
                team_organization_id=team.id)
    user.set_password('x')
    db.session.add(user)
    db.session.commit()
    player = db.session.get(Player, players[0].id)
    player.user_id = user.id
    db.session.commit()
    other = stats_data.build_team('Bravo', 'bravo')
    db.session.add(Tournament(name='Bravo Secret Cup', season='2026',
                              team_organization_id=other.id))
    db.session.commit()
    return {'team': team.id, 'other': other.id, 'coach': coach, 'player_id': player.id,
            'player': stats_data.Client(app, user.id, team.id)}


def test_players_cannot_delete_points_or_add_games(season):
    point_id = Point.query.first().id
    games = Game.query.count()
    season['player'].post(f'/points/delete/{point_id}')
    season['player'].post('/games/add', data={'opponent': 'X', 'date': '2026-06-01'})
    db.session.expire_all()
    assert db.session.get(Point, point_id) is not None
    assert Game.query.count() == games


def test_player_goals_are_escaped(season):
    pid = season['player_id']
    season['player'].post(f'/team/player/{pid}/update_goals',
                          data={'short_term_goals': f'{XSS}\nline two'})
    page = season['coach'].get(f'/team/player/{pid}').get_data(as_text=True)
    assert XSS not in page and '&lt;img src=x' in page


def test_markdown_and_embeds_drop_script(app):
    from flask import render_template_string
    with app.test_request_context():
        md = render_template_string('{{ x|markdown }}', x=f'**hi** <script>alert(1)</script>{XSS}'
                                    '[a](javascript:alert(1))')
        assert '<strong>hi</strong>' in md
        assert '<script' not in md and 'onerror' not in md and 'javascript:' not in md
        embed = render_template_string('{{ x|embed_html }}', x=(
            '<iframe src="https://ultiplay.app/e/1" width="600"></iframe>'
            '<iframe src="javascript:alert(1)" onload="alert(1)"></iframe><script>x</script>'))
        assert '<iframe src="https://ultiplay.app/e/1" width="600"></iframe>' in embed
        assert 'javascript:' not in embed and 'onload' not in embed and '<script' not in embed


def test_names_cannot_break_out_of_chart_scripts(season):
    game = Game.query.first()
    game.opponent = '</script><script>alert(1)</script>'
    db.session.commit()
    page = season['coach'].get('/stats/team').get_data(as_text=True)
    assert '</script><script>alert(1)' not in page


def test_dropdowns_only_list_this_teams_rows(season):
    from app.models.scouting import ScoutingReport
    db.session.add(ScoutingReport(team_name='Ka-Pow', team_organization_id=season['team']))
    db.session.commit()  # the filters show once there's a report
    page = season['coach'].get('/scouting/').get_data(as_text=True)
    assert 'alpha Tour 1' in page and 'Bravo Secret Cup' not in page


def test_quick_checkin_is_for_admins_and_this_team(season):
    session = SessionPlan(title='Practice', team_organization_id=season['team'])
    outsider = Player(name='Outsider', team_organization_id=season['other'])
    db.session.add_all([session, outsider])
    db.session.commit()
    url = f'/sessions/s{session.number}/quick_checkin'
    season['player'].post(url, json={'player_id': season['player_id'], 'status': 'present'})
    assert season['coach'].post(url, json={'player_id': outsider.id, 'status': 'present'}).status_code == 404
    assert Attendance.query.count() == 0
    # It records attendance (it used to put present/late into RSVPs)
    assert season['coach'].post(url, json={'player_id': season['player_id'], 'status': 'yes'}).status_code == 400
    assert season['coach'].post(url, json={'player_id': season['player_id'], 'status': 'present'}).status_code == 200
    assert Attendance.query.one().status == 'present' and SessionRSVP.query.count() == 0


@pytest.mark.parametrize('target', ['//evil.example', '/\\evil.example', 'https://evil.example',
                                    'javascript:alert(1)'])
def test_login_never_redirects_off_site(app, season, target):
    client = app.test_client()
    r = client.post(f'/auth/login?next={target}', data={'username': 'pl', 'password': 'x'})
    assert r.status_code == 302 and 'evil' not in r.location and 'javascript' not in r.location


def test_security_headers(season):
    r = season['coach'].get('/')
    assert r.headers['X-Content-Type-Options'] == 'nosniff'
    assert r.headers['X-Frame-Options'] == 'SAMEORIGIN'


def test_login_cookies_are_secure_by_default():
    from config import Config
    assert Config.SESSION_COOKIE_SECURE and Config.REMEMBER_COOKIE_SECURE
    assert Config.SESSION_COOKIE_SAMESITE == 'Lax'


@pytest.mark.parametrize('url,resolves_to,ok', [
    ('https://i.imgur.com/a.png', '151.101.0.193', True),
    ('http://169.254.169.254/latest/meta-data/', '169.254.169.254', False),
    ('http://localhost:5432/', '127.0.0.1', False),
    ('http://intranet/', '10.0.0.5', False),
    ('http://rebind.example/', '::1', False),
    ('file:///etc/passwd', None, False),
    ('ftp://example.com/x', '93.184.216.34', False),
])
def test_pdf_renderer_only_fetches_public_urls(monkeypatch, url, resolves_to, ok):
    """Exports render text people typed in a server-side browser, so it must
    not be able to reach internal addresses."""
    import socket
    from app.utils import pdf
    monkeypatch.setattr(socket, 'getaddrinfo',
                        lambda *a, **kw: [(None, None, None, '', (resolves_to, 0))])
    assert pdf.is_public_url(url) is ok


def test_pages_send_a_content_security_policy(season):
    r = season['coach'].get('/')
    assert "object-src 'none'" in r.headers['Content-Security-Policy']
    assert 'report-uri /csp-report' in r.headers['Content-Security-Policy-Report-Only']


def test_csp_reports_are_accepted_without_login(app):
    r = app.test_client().post('/csp-report', data='{"csp-report": {"blocked-uri": "https://evil.example"}}',
                               content_type='application/csp-report')
    assert r.status_code == 204


def test_expired_form_shows_a_page_not_json(app, season):
    app.config['WTF_CSRF_ENABLED'] = True
    r = season['coach'].post('/games/add', data={'opponent': 'X'})
    app.config['WTF_CSRF_ENABLED'] = False
    assert r.status_code == 400 and r.mimetype == 'text/html'
    assert 'refresh the page' in r.get_data(as_text=True)


def test_sentry_starts_only_when_configured(monkeypatch):
    import sentry_sdk
    from app import create_app
    from tests.conftest import TestConfig
    calls = []
    monkeypatch.setattr(sentry_sdk, 'init', lambda **kw: calls.append(kw))

    class WithSentry(TestConfig):
        TESTING = False
        SENTRY_DSN = 'https://key@example.ingest.sentry.io/1'
    create_app(WithSentry)
    assert calls and calls[0]['send_default_pii'] is False


def test_privacy_policy_is_public_and_matches_the_setup(app):
    app.config.update(SITE_OPERATOR='Herd Ultimate Ltd', PRIVACY_CONTACT_EMAIL='privacy@herd.example',
                      BACKUP_RETENTION_DAYS=14, SENTRY_DSN=None)
    page = app.test_client().get('/privacy').get_data(as_text=True)
    assert 'Herd Ultimate Ltd runs Ultimate Coach' in page
    assert 'mailto:privacy@herd.example' in page and 'kept for 14 days' in page
    assert 'Sentry' not in page  # only listed when it's switched on
    app.config['SENTRY_DSN'] = 'https://key@example.ingest.sentry.io/1'
    assert 'Sentry' in app.test_client().get('/privacy').get_data(as_text=True)
    for url in ('/auth/register-team', '/auth/join', '/'):
        assert '/privacy' in app.test_client().get(url).get_data(as_text=True), url


def test_remember_me_lasts_30_days():
    from datetime import timedelta
    from config import Config
    assert Config.REMEMBER_COOKIE_DURATION == timedelta(days=30)


QUOTE_BREAK = "Herd'); window.__xss = 1; //"


def test_names_in_inline_handlers_stay_strings(app):
    """A name inside an onsubmit/oninput handler is JavaScript once the
    browser decodes the attribute, so an HTML-escaped ' still ends the
    string. Team names (set by team admins and by new clubs signing up, and
    shown to the superadmin on Manage Teams), squad names and session
    template names must reach those handlers as JSON strings."""
    import html
    import re
    from datetime import date
    from app.models.schedule import SessionTemplate
    from app.models.season import Squad

    team = stats_data.build_team(QUOTE_BREAK, 'quote-team')
    admin = stats_data.build_admin(team, 'quote-admin', superadmin=False)
    session = SessionPlan(title='Tuesday', date=date(2026, 6, 2), team_organization_id=team.id)
    db.session.add_all([session, Squad(name=QUOTE_BREAK, team_organization_id=team.id),
                        SessionTemplate(name=QUOTE_BREAK, blocks=[], team_organization_id=team.id)])
    db.session.commit()
    superadmin = stats_data.build_admin(stats_data.build_team('Site', 'site'), 'site-owner', superadmin=True)
    client = stats_data.Client(app, admin.id, team.id)
    pages = [(stats_data.Client(app, superadmin.id, team.id), '/teams/'),
             (client, '/team/seasons/'), (client, session_path(session.id, '/plan'))]
    handlers = []
    for who, url in pages:
        page = who.get(url).get_data(as_text=True)
        found = [html.unescape(h) for h in re.findall(r'\son\w+="([^"]*)"', page) if '__xss' in html.unescape(h)]
        assert found, url
        handlers += found
    for handler in handlers:
        assert QUOTE_BREAK not in handler, handler


JS_LINK = 'javascript://example.com/%0aalert(document.cookie)'


def test_game_video_links_must_be_web_links(season):
    """Game video links are printed as links on the games pages. WTForms'
    URL() check lets javascript://host/%0a... through, and adding several
    games at once didn't check the links at all."""
    coach = season['coach']
    coach.post('/games/add', data={'opponent': 'Single', 'date': '2026-06-01', 'tournament_id': '0',
                                   'youtube_link': JS_LINK})
    coach.post('/games/add_multiple', data={'opponent[]': ['Bulk', 'Bulk ok'], 'date[]': ['2026-06-02'] * 2,
                                            'youtube_link[]': [JS_LINK, 'https://youtu.be/abc12345678']})
    db.session.expire_all()
    assert Game.query.filter_by(opponent='Single').first() is None or \
        Game.query.filter_by(opponent='Single').first().youtube_link is None
    assert Game.query.filter_by(opponent='Bulk').one().youtube_link is None
    assert Game.query.filter_by(opponent='Bulk ok').one().youtube_link == 'https://youtu.be/abc12345678'
    assert not Game.query.filter(Game.youtube_link.like('javascript%')).count()


def test_pillow_imagemath_is_not_used():
    """CI skips a Pillow alert (CVE-2026-137940) because only ImageMath is
    affected. If this fails, update Pillow to a fixed version first."""
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    files = [*root.glob('*.py'), *(root / 'app').rglob('*.py')]
    assert len(files) > 50
    assert [str(f) for f in files if 'ImageMath' in f.read_text(encoding='utf-8')] == []
