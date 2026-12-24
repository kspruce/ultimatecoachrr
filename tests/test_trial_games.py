"""Games at a trial rotated across pitches: the draw, filming, changes by
hand, mini teams, and a sheet for each game."""
import itertools
import math

import pytest

from app import db
from app.models.trial import TrialActivity, TrialAssignment, TrialDay, Trialist, TrialScan
from app.utils.trial_games import draw, game_problems
from tests.test_trial_sheets import pages, photo
from tests.test_trial_stations import day, get  # noqa: F401
from tests.test_trials import club, html, open_up  # noqa: F401


@pytest.mark.parametrize('teams', [2, 3, 4, 5, 6, 8, 10])
def test_draw_is_fair_and_everyone_is_filmed(teams):
    everyone = range(201, 201 + teams)
    for pitches, rounds, filmed in itertools.product((1, 2, 3, 5), (1, 2, 3, 4), ((), (1,), (1, 3))):
        if filmed and max(filmed) > pitches:
            continue
        games = draw(everyone, pitches, rounds, filmed)
        at_once = min(pitches, teams // 2)
        played, on_film = dict.fromkeys(everyone, 0), set()
        assert len(games) == rounds
        for row in games:
            now = [t for game in row if game for t in game]
            assert len(row) == pitches and len(now) == len(set(now)) == 2 * at_once
            for t in now:
                played[t] += 1
            on_film.update(t for p in filmed for t in row[p - 1] or ())
        assert max(played.values()) - min(played.values()) <= 1, (pitches, rounds, filmed)
        if filmed and math.ceil(teams / 2) <= rounds * min(len(filmed), at_once):
            assert on_film == set(everyone), (pitches, rounds, filmed)
    assert draw(everyone, 2, 3, (1,)) == draw(everyone, 2, 3, (1,))


def test_draw_has_no_needless_rematches_and_keeps_kinds_apart():
    met = [frozenset(g) for row in draw(range(1, 5), 2, 3, (2,)) for g in row]
    assert len(set(met)) == 6  # everyone plays everyone
    kinds = {t: 'f' if t < 4 else 'm' for t in range(1, 8)}
    games = [g for row in draw(range(1, 8), 3, 4, (1,), kinds) for g in row if g]
    assert len(games) == 12 and all(kinds[a] == kinds[b] for a, b in games)


@pytest.fixture
def scrims(club, day):  # noqa: F811
    """The day's Scrim across two pitches, the first filmed, for four teams of three."""
    c, scrim = day['c'], day['acts']['Scrim']
    form = {'kind': 'game', 'title': 'Scrim', 'split': 'teams', 'minutes': '10', 'pitches': '2', 'rounds': '3',
            'swap_minutes': '2', 'filmed': '1'}
    c.post(f'/trials/activities/{scrim}', data=form)
    c.post(day['url'] + '/groups', data={'split': 'teams', 'count': '4'})
    return {**day, 'scrim': scrim, 'form': form}


def scrim(d):
    row = get(d)
    return row, next(a for a in row.items if a.id == d['scrim'])


def test_scrims_rotate_and_redraw_when_teams_change(app, club, scrims):  # noqa: F811
    c, url, act = scrims['c'], scrims['url'], f"/trials/activities/{scrims['scrim']}"
    row, game = scrim(scrims)
    assert game.total_minutes == 34 and [at.strftime('%H:%M') for at, _, _ in row.rounds_of(game)] == [
        '11:24', '11:36', '11:48']
    assert game_problems(row, game) == []
    page = html(c.get(url))
    assert 'Team 1' in page and 'aria-label="Filmed"' in page and '11:48' in page
    before = game.fixtures['games']
    c.post(act + '/games', data={'action': 'again'})
    assert scrim(scrims)[1].fixtures['seed'] == 1

    # By hand: a team down twice at once is allowed but pointed out, and kept until the teams change
    c.post(act + '/games', data={'x_1_1_a': '201', 'x_1_1_b': '202', 'x_1_2_a': '201', 'x_1_2_b': '203',
                                 'x_2_1_a': '202', 'x_2_1_b': '202', 'x_3_1_a': '999', 'x_3_1_b': '203'})
    row, game = scrim(scrims)
    assert game.fixtures['games'] == [[[201, 202], [201, 203]], [None, None], [None, None]]
    said = ' '.join(game_problems(row, game))
    assert 'Round 1: Team 1 down for more than one game' in said and 'No games yet for Team 4' in said
    assert 'Not on a filmed pitch: Team 3, Team 4' in said
    c.post(act, data={**scrims['form'], 'minutes': '12', 'filmed': '1, 2'})
    assert scrim(scrims)[1].fixtures['games'][1] == [None, None]  # times and filming don't undo it
    page = html(c.post(url + '/groups', data={'split': 'teams', 'count': '5'}, follow_redirects=True))
    assert 'changed by hand have been worked out again' in page
    row, game = scrim(scrims)
    assert len(before) == 3 and all(len(resting) == 1 for _, _, resting in row.rounds_of(game))
    # Too few rounds to film everyone, and pitches that don't exist
    page = html(c.post(act, data={**scrims['form'], 'rounds': '1', 'filmed': '1 and 7'}, follow_redirects=True))
    assert 'check which are filmed' in page and 'Not on a filmed pitch' in page
    # Back to one game with no rotation; other dates' copies are drawn for their own teams
    c.post(f"/trials/days/{club['days'][1]}/copy-plan", data={'from': scrims['id']})
    c.post(act, data={**scrims['form'], 'pitches': ''})
    assert scrim(scrims)[1].fixtures is None and scrim(scrims)[1].total_minutes == 10
    copy = next(a for a in db.session.get(TrialDay, club['days'][1]).items if a.title == 'Scrim')
    assert copy.has_games and copy.fixtures['games'] == []
    assert c.get(f"/trials/days/{club['days'][1]}").status_code == 200
    assert club['c']['player'].post(act + '/games', data={}).status_code == 404


def test_a_sheet_for_each_game_with_both_teams(app, club, scrims):  # noqa: F811
    c, url, guest, coach = scrims['c'], scrims['url'], scrims['guest'], scrims['coach']
    c.post(url + '/assessors', data={f'w_{guest}_teams': '202', f"w_{coach}_{scrims['scrim']}": 'p1'})
    assert {(a.author_key, a.activity_id, a.group) for a in TrialAssignment.query} == {
        (guest, None, 202), (coach, scrims['scrim'], 1001)}
    row, game = scrim(scrims)
    names = {t: [s.trialist.name for s in row.signups if s.team == t] for t in row.groups_in('teams')}

    def sheets(who):
        found = [p for p in pages(html(c.get(f'{url}/print?part=drills&for={who}'))) if 'class="game"' in p]
        return found[0].split('<article')[1:] if found else []
    # Following a team: their three games, the team first and then who they're playing
    mine = sheets(guest)
    assert len(mine) == 3
    for text, (at, games, _) in zip(mine, row.rounds_of(game)):
        _, a, b = next(g for g in games if 202 in g[1:])
        other = a if b == 202 else b
        assert at.strftime('%H:%M') in text and f'Team 2 v {row.group_name(other)}' in text
        cut = text.index(f'Playing against: {row.group_name(other)}')
        assert all(text.index(n) < cut for n in names[202]) and all(text.index(n) > cut for n in names[other])
    # Staying at a pitch: every game on it, both teams alike
    stays = sheets(coach)
    assert len(stays) == 3 and all('Pitch 1 (filmed)' in t and 'Playing against' not in t for t in stays)
    # Games nobody is at have a sheet with no name, so none is missed
    everything = html(c.get(url + '/print?part=drills'))
    assert everything.count('<article') == 6 + sum(1 for _, games, _ in row.rounds_of(game)
                                                   for p, a, b in games if p == 2 and 202 not in (a, b))
    schedule, = pages(html(c.get(url + '/print?part=schedule')))
    assert 'Pitch 1 (filmed)' in schedule and '11:36' in schedule

    phone = html(club['anon'].get(f"/trials/assess/{scrims['code']}/days/{scrims['id']}"))
    assert "You're watching Team 2" in phone and 'class="on"' in phone and 'value="201 ' in phone
    assert "You're staying at Pitch 1 (filmed)" in html(club['c']['coach'].get(url + '/assess'))
    # A photo of one opens on those two teams
    c.post(url + '/sheets', data={'assessor': coach, 'activity': scrims['scrim'], 'group': '201 203',
                                  'photos': (photo((40, 30)), 'a.jpg')})
    scan = TrialScan.query.one()
    assert (scan.group, scan.other_group) == (201, 203)
    assert 'data-group="201 203"' in html(c.get(f'/trials/sheets/{scan.id}'))
    assert 'Team 1 v Team 3' in html(c.get(url + '/sheets'))
    # One pitch fewer: nobody is left at the one that's gone
    c.post(url + '/assessors', data={f"w_{coach}_{scrims['scrim']}": 'p2'})
    c.post(f"/trials/activities/{scrims['scrim']}", data={**scrims['form'], 'pitches': '1'})
    assert TrialAssignment.query.count() == 0


def test_mini_teams_for_3v3(app, club, day):  # noqa: F811
    c, url = day['c'], day['url']
    c.post(url + '/activities', data={'kind': 'game', 'title': '3v3', 'split': 'minis', 'minutes': '8', 'pitches': '2',
                                      'rounds': '3', 'filmed': '2'})
    assert 'Make at least two teams' in html(c.get(url))
    c.post(url + '/groups', data={'split': 'minis', 'size': '3'})
    row = get(day)
    assert row.groups_in('minis') == [301, 302, 303, 304] and row.group_name(301) == 'Mini 1'
    game = next(a for a in row.items if a.title == '3v3')
    assert game_problems(row, game) == []
    # FMPs and MMPs apart: they only play their own
    c.post(url + '/groups', data={'split': 'minis', 'size': '3', 'apart': '1'})
    row = get(day)
    kind = {s.mini_team: s.trialist.matchup for s in row.signups}
    assert [row.group_name(n) for n in row.groups_in('minis')] == ['FMP mini 1', 'FMP mini 2', 'MMP mini 1', 'MMP mini 2']
    game = next(a for a in row.items if a.title == '3v3')
    assert all(kind[a] == kind[b] for _, games, _ in row.rounds_of(game) for _, a, b in games)
    # An odd one out makes a team of four, and the FMP names go when they're dealt together
    db.session.delete(Trialist.query.filter_by(name='P00').one())
    db.session.commit()
    c.post(url + '/groups', data={'split': 'minis', 'size': '3'})
    row = get(day)
    sizes = [sum(1 for s in row.signups if s.mini_team == n) for n in row.groups_in('minis')]
    assert sorted(sizes) == [3, 4, 4] and row.group_names is None
    assert c.post(url + '/groups', data={'split': 'minis', 'size': '1'}).status_code == 302
    for tab in ('minis', 'assessors'):
        assert c.get(f'{url}/groups?tab={tab}').status_code == 200
    # Shared with trialists, their own games show
    open_up(club)
    get(day).show_plan = True
    db.session.commit()
    s = next(s for s in get(day).signups if s.mini_team)
    shown = html(club['anon'].get(f'/trials/my/{s.trialist.access_code}'))
    assert 'Pitch 2 (filmed): v Mini' in shown and TrialActivity.query.filter_by(title='3v3').one().rounds == 3
