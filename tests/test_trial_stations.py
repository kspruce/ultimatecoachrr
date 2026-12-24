"""A trial day's timetable: stations that groups rotate round, FMP and MMP
groups, scrim teams from combined groups, and who assesses what."""
import pytest

from app import db
from app.models.trial import TrialActivity, TrialAssignment, TrialDay, Trialist, TrialScan, TrialSignup
from app.utils.trial_import import read_people
from tests.test_trial_sheets import pages, photo
from tests.test_trials import assessor, club, html, open_up, register  # noqa: F401


@pytest.fixture
def day(club):  # noqa: F811
    """Warm-up, 3v3, three stations of 15 minutes, then scrims. Twelve people, half FMP."""
    day_id, c = club['days'][0], club['c']['captain']
    add = lambda **d: c.post(f'/trials/days/{day_id}/activities', data=d)  # noqa: E731
    add(kind='warmup', title='Warm-up', minutes='15')
    add(kind='game', title='Mini 3v3', minutes='20')
    c.post(f'/trials/days/{day_id}/stations', data={
        'title': 'Drills', 'minutes': '15', 'swap_minutes': '2', 'split': 'groups',
        'drill': ['', '', '', ''], 'station': ['Endzone', 'Marking', 'Deep', '']})
    add(kind='game', title='Scrim', minutes='40', split='teams')
    row = db.session.get(TrialDay, day_id)
    for n in range(12):
        t = Trialist(team_organization_id=row.team_organization_id, trial_id=row.trial_id, name=f'P{n:02}', shirt=n,
                     matchup='female' if n % 2 else 'male', position='handler' if n % 3 else 'cutter')
        t.signups.append(TrialSignup(team_organization_id=row.team_organization_id, day=row))
        db.session.add(t)
    db.session.commit()
    guest_id, code = assessor(club)
    return {'id': day_id, 'url': f'/trials/days/{day_id}', 'guest': f'a{guest_id}', 'code': code, 'c': c,
            'coach': f"u{club['coach']}", 'acts': {a.title: a.id for a in TrialActivity.query}}


def get(day):
    db.session.expire_all()
    return db.session.get(TrialDay, day['id'])


def plan(row):
    block = next(a for a in row.items if a.is_block)
    return [(at.strftime('%H:%M'), [''.join(row.group_name(g)[-1] for g in groups) for _, groups in stations])
            for at, stations in row.turns(block)]


def test_groups_go_round_the_stations_on_time(app, club, day):  # noqa: F811
    row = get(day)
    assert [a.title for a in row.items] == ['Warm-up', 'Mini 3v3', 'Drills', 'Scrim']
    assert [a.title for a in row.watched] == ['Mini 3v3', 'Endzone', 'Marking', 'Deep', 'Scrim']
    assert [at.strftime('%H:%M') for at, _ in row.run_sheet] == ['10:00', '10:15', '10:35', '11:24']  # 3 x 15 + 2 x 2
    assert row.planned_minutes == 124
    day['c'].post(day['url'] + '/groups', data={'count': '3'})
    assert plan(get(day)) == [('10:35', ['1', '2', '3']), ('10:52', ['3', '1', '2']), ('11:09', ['2', '3', '1'])]
    # Fewer groups leave a station empty, more share, and everyone still does everything once
    for count in range(1, 8):
        day['c'].post(day['url'] + '/groups', data={'count': str(count)})
        turns = plan(get(day))
        for station in range(3):
            assert sorted(''.join(t[1][station] for t in turns)) == [str(n) for n in range(1, count + 1)]
        for _, stations in turns:
            assert sorted(''.join(stations)) == [str(n) for n in range(1, count + 1)]
    assert '10:52' in html(day['c'].get(day['url']))


def test_changing_moving_copying_and_removing_stations(app, club, day):  # noqa: F811
    c, acts = day['c'], day['acts']
    c.post(day['url'] + '/activities', data={'block': acts['Drills'], 'title': 'Hucks', 'kind': 'test',
                                             'result_unit': 'out of 10', 'minutes': '99', 'split': 'teams'})
    c.post(f"/trials/activities/{acts['Deep']}", data={'action': 'up'})
    c.post(f"/trials/activities/{acts['Scrim']}", data={'action': 'up'})
    row = get(day)
    block = next(a for a in row.items if a.is_block)
    assert [s.title for s in block.stations] == ['Endzone', 'Deep', 'Marking', 'Hucks']
    assert [a.title for a in row.items] == ['Warm-up', 'Mini 3v3', 'Scrim', 'Drills']
    assert block.total_minutes == 66 and block.stations[3].minutes is None and block.stations[3].split_used == 'groups'

    other = db.session.get(TrialDay, club['days'][1])
    c.post(f'/trials/days/{other.id}/copy-plan', data={'from': day['id']})
    db.session.expire_all()
    copy = next(a for a in other.items if a.is_block)
    assert [s.title for s in copy.stations] == ['Endzone', 'Deep', 'Marking', 'Hucks'] and copy.swap_minutes == 2
    assert len(other.activities) == 8 and other.items[2].split == 'teams'

    c.post(f"/trials/activities/{acts['Marking']}", data={'action': 'delete'})
    assert len(get(day).activities) == 7
    c.post(f"/trials/activities/{acts['Drills']}", data={'action': 'delete'})
    assert [a.title for a in get(day).activities] == ['Warm-up', 'Mini 3v3', 'Scrim']
    assert len(other.activities) == 8
    # Another club's block, or another date's, can't be added to
    assert c.post(day['url'] + '/activities', data={'block': copy.id, 'title': 'x'}).status_code == 404
    assert c.post(day['url'] + '/stations', data={'station': ['', '']}).status_code == 302
    assert len(get(day).activities) == 3


def test_fmp_and_mmp_groups_then_scrim_teams_from_them(app, club, day):  # noqa: F811
    c, url = day['c'], day['url']
    unknown = Trialist.query.filter_by(name='P00').one()
    unknown.matchup = None
    db.session.commit()
    page = html(c.post(url + '/groups', data={'split': 'matchup', 'count': '1', 'mmp_count': '2'}, follow_redirects=True))
    assert '1 not placed' in page
    row = get(day)
    assert [row.group_name(n) for n in row.groups_in('matchup')] == ['FMP', 'MMP 1', 'MMP 2']
    for s in row.signups:
        name = row.group_name(s.match_group) if s.match_group else ''
        assert name[:3] == s.trialist.matchup_short and s.group is None
    c.post(url + '/groups', data={'split': 'matchup', 'count': '2', 'mmp_count': '2'})
    c.post(f"/trials/activities/{day['acts']['Drills']}", data={'title': 'Drills', 'minutes': '15', 'split': 'matchup'})
    row = get(day)
    # Four groups at three stations: the pair sharing one are both FMP
    first = [groups for _, groups in row.turns(next(a for a in row.items if a.is_block))[0][1]]
    assert first == [[101, 102], [151], [152]]

    c.post(url + '/groups/combine', data={'split': 'matchup', 't_101': '1', 't_151': '1', 't_102': '2', 't_152': '2'})
    row = get(day)
    assert row.team_count == 2 and all(s.team == {101: 201, 151: 201, 102: 202, 152: 202, None: None}[s.match_group]
                                       for s in row.signups)
    # By hand, with names; groups made another way are left alone
    first = next(s for s in row.signups if s.team == 201)
    c.post(url + '/groups/save', data={'split': 'teams', 'count': '2', 'name_201': 'Sharks', 'name_202': 'Team 2',
                                       **{f'g_{s.id}': '202' if s is first else s.team or '' for s in row.signups}})
    row = get(day)
    assert row.group_names == {'201': 'Sharks'} and db.session.get(TrialSignup, first.id).team == 202
    assert len(row.groups_in('matchup')) == 4
    # Mixed groups combine too, and nonsense is refused
    c.post(url + '/groups', data={'count': '4'})
    c.post(url + '/groups/combine', data={'split': 'groups', 't_1': '1', 't_2': '1', 't_3': '2', 't_4': '2'})
    row = get(day)
    assert all((s.team - 200) == (s.group + 1) // 2 for s in row.signups if s.team) and row.team_count == 2
    assert c.post(url + '/groups', data={'split': 'nope', 'count': '2'}).status_code == 400
    c.post(url + '/groups', data={'split': 'teams', 'count': '0'})
    assert get(day).team_count == 2
    for tab in ('groups', 'matchup', 'teams', 'assessors', 'nonsense'):
        assert c.get(f'{url}/groups?tab={tab}').status_code == 200


def test_one_assessor_stays_at_a_drill_and_one_goes_round_with_a_group(app, club, day):  # noqa: F811
    c, url, acts = day['c'], day['url'], day['acts']
    guest, coach = day['guest'], day['coach']
    c.post(url + '/groups', data={'count': '3'})
    c.post(url + '/groups', data={'split': 'teams', 'count': '2'})
    c.post(url + '/assessors', data={
        f'w_{guest}_groups': '1', f"w_{guest}_{acts['Drills']}": f"s{acts['Marking']}", f'w_{guest}_teams': '202',
        f'w_{coach}_groups': '2', f"w_{coach}_{acts['Mini 3v3']}": '-1', f'w_{coach}_teams': '1'})
    assert {(a.author_key, a.activity_id, a.group) for a in TrialAssignment.query} == {
        (guest, None, 1), (guest, acts['Marking'], 0), (guest, None, 202),
        (coach, None, 2), (coach, acts['Mini 3v3'], -1)}  # group 1 isn't a team
    page = html(c.get(url + '/groups?tab=assessors'))
    assert 'Guest Gail stays here' in page and 'tr-coach going round with them' in page
    assert f"value=\"s{acts['Marking']}\" selected" in page

    sheets = pages(html(c.get(url + '/print?part=drills&for=' + guest)))
    titles = [t for s in sheets for t in ('Mini 3v3', 'Marking', 'Endzone', 'Deep', 'Scrim') if f'<h1>{t}</h1>' in s]
    assert titles == ['Mini 3v3', 'Marking', 'Scrim']
    # Staying put: everyone, under the time each group arrives
    marking = sheets[1]
    assert marking.index('10:35 Group 2') < marking.index('10:52 Group 1') < marking.index('11:09 Group 3')
    assert all(f'P{n:02}' in marking for n in range(12))
    # Going round: one sheet, a column for each drill in the order they reach it
    walk, = pages(html(c.get(url + '/print?part=drills&for=' + coach)))
    assert walk.index('10:35 Marking') < walk.index('10:52 Deep') < walk.index('11:09 Endzone')
    assert 'Group 2' in walk and walk.count('class="who">P') == 4
    # Nobody has group 3, or team 1 in the scrim: a sheet each with no name
    blank = [s for s in pages(html(c.get(url + '/print?part=drills'))) if 'class="line"' in s]
    assert [('Mini 3v3' in s, 'Drills' in s, 'Scrim' in s) for s in blank] == [
        (True, False, False), (True, False, False), (False, True, False), (False, True, False), (False, False, True)]
    assert len(pages(html(c.get(url + '/print?part=overall')))) == 2
    # A photo of that sheet opens on the first station, for that group
    c.post(url + '/sheets', data={'assessor': coach, 'activity': acts['Drills'], 'group': '2',
                                  'photos': (photo((40, 30)), 'a.jpg')})
    typing = html(c.get(f'/trials/sheets/{TrialScan.query.one().id}'))
    assert f'data-start="note-{acts["Endzone"]}"' in typing and 'data-group="2"' in typing
    schedule, = pages(html(c.get(url + '/print?part=schedule')))
    assert '10:52' in schedule and 'Scrim teams' in schedule and 'Guest Gail' in schedule

    mine = html(club['anon'].get(f"/trials/assess/{day['code']}/days/{day['id']}"))
    assert "You're staying at Marking" in mine and "You're watching Team 2" in mine
    assert f'data-view="note-{acts["Scrim"]}" data-group="202"' in mine
    # Changing how a block is split means choosing its group again
    c.post(url + '/assessors', data={f"w_{guest}_{acts['Drills']}": '3'})
    c.post(f"/trials/activities/{acts['Drills']}", data={'title': 'Drills', 'minutes': '15', 'split': 'matchup'})
    assert TrialAssignment.query.count() == 0


def test_shirt_numbers_come_from_the_trialist(app, club, day):  # noqa: F811
    open_up(club)
    _, (_, code) = register(club, 'Sam Open', [day['id']], shirt='7')
    page = f'/trials/my/{code}'
    assert "wearing number <strong>7</strong>" in html(club['anon'].get(page))
    details = {'action': 'details', 'name': 'Sam', 'email': 'sam@example.com'}
    club['anon'].post(page, data={**details, 'shirt': '12a'})
    assert Trialist.query.filter_by(access_code=code).one().shirt == 7
    club['anon'].post(page, data=details)  # an older page left open doesn't wipe it
    assert Trialist.query.filter_by(access_code=code).one().shirt == 7
    sam = Trialist.query.filter_by(access_code=code).one()
    # Two people in 7: allowed, and pointed out. 0 is a number too.
    register_page = html(day['c'].get(day['url']))
    assert 'are both down as <b>7</b>' in register_page and '>0</span>' in register_page
    zero = Trialist.query.filter_by(name='P00').one()
    day['c'].post(day['url'] + '/shirts', data={f'n_{sam.id}': '70', f'n_{zero.id}': ''})
    db.session.expire_all()
    assert sam.shirt == 70 and zero.shirt is None
    assert '1 missing' in html(day['c'].get(day['url']))
    assert 'What shirt number will you wear?' in html(club['anon'].get(f'/trials/my/{zero.access_code}'))
    found, _ = read_people('Name\tEmail\tYour mobile number\tShirt number\tShirt size\nA B\ta@example.com\t07700 900001\t23\tM')
    assert (found[0]['shirt'], found[0]['phone']) == (23, '07700 900001')


def test_trialists_see_where_to_go_if_the_plan_is_shared(app, club, day):  # noqa: F811
    open_up(club)
    day['c'].post(day['url'] + '/groups', data={'count': '3'})
    s = get(day).signups[0]
    page = lambda: html(club['anon'].get(f'/trials/my/{s.trialist.access_code}'))  # noqa: E731
    assert 'Endzone' not in page()
    get(day).show_plan = True
    db.session.commit()
    shown = page()
    assert f'Group {s.group}' in shown and shown.count('10:52') == 1 and 'Endzone' in shown
