"""Pages with drawings, charts, sortable tables and calendars, opened with
every other site blocked: each draws, with no errors on the page.

Needs Playwright and its Chromium (CI installs them); skipped otherwise.
Uses the same DRILL_TEST_CHROMIUM setting as the drill editor test."""
import pytest

from app import db
from app.demo import DEMO_TOUR_PLAYER, build
from app.models.drill import SavedDrill
from app.models.game import Game
from app.models.playbook import Play
from app.models.player import Player
from app.models.user import User
from tests.test_drill_editor_browser import browser, live_server, logged_in_page  # noqa: F401

pytest.importorskip('playwright.sync_api')

DRAWN = """() => [...document.querySelectorAll('canvas')].filter(c => c.offsetParent && c.width &&
    c.getContext('2d').getImageData(0, 0, c.width, c.height).data.some(v => v)).length"""


def test_everything_draws_without_any_other_site(app, live_server, browser):  # noqa: F811
    team = build(app)
    game = Game.query.filter(Game.our_score > 0).first().id
    player = Player.query.filter_by(name=DEMO_TOUR_PLAYER).one().id
    play = Play.query.first().id
    drill = SavedDrill.query.filter(SavedDrill.diagrams.any()).first().id
    page = logged_in_page(app, browser, live_server, User.query.filter_by(username='Coach Jess').one(), team)
    db.session.remove()
    pages = [  # (address, canvases drawn, something else that shows it worked)
        ('/sessions/drills/editor', 1, None), (f'/sessions/drills/{drill}', 1, None),
        (f'/playbook/plays/{play}', 1, None), (f'/stats/game/{game}', 2, '.dataTables_wrapper'),
        (f'/stats/player/{player}', 1, None), ('/stats/team', 1, None),
        ('/team/', 0, '.dataTables_wrapper'), ('/auth/users', 0, '.dataTables_filter input'),
        ('/sessions/attendance_analytics', 1, '.dataTables_wrapper'),
        (f'/sessions/player_attendance/{player}', 1, '.dataTables_wrapper'), ('/calendar', 0, '.fc-view')]
    for path, canvases, selector in pages:
        assert page.goto(live_server + path).status == 200, path
        if selector:
            page.wait_for_selector(selector, timeout=10000)
        if canvases:
            page.wait_for_function(f'() => ({DRAWN})() >= {canvases}', timeout=10000)
        assert page.errors == [], path
