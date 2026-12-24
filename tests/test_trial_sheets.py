"""Trials on paper: groups, who watches whom, printed sheets, photos of them,
notes per drill, and people pasted from last year's sheet."""
import csv
import io
import re

import pytest
from PIL import Image

from app import db
from app.models.trial import (Trial, TrialActivity, TrialAssignment, TrialDay, TrialDrillNote, Trialist, TrialNote,
                              TrialResult, TrialScan, TrialScore, TrialSignup)
from app.utils.trial_import import read_people
from tests.test_trials import Anon, assessor, club, html, open_up, register  # noqa: F401
from tests.test_teams import make_user
from tests import stats_data


@pytest.fixture
def day(club):  # noqa: F811
    """A drill, a test and a break; six people; one guest assessor."""
    day_id = club['days'][0]
    for kind, title, unit in (('drill', 'Break mark', ''), ('test', 'Sprint', 's'), ('break', 'Water', '')):
        club['c']['coach'].post(f'/trials/days/{day_id}/activities',
                                data={'kind': kind, 'title': title, 'minutes': '20', 'result_unit': unit})
    club['c']['coach'].post(f"/trials/{club['trial']}/people/add", data={
        'people': '\n'.join(f'Player {n}, p{n}@example.com, 07700 90000{n}' for n in range(1, 7)), 'days': [day_id]})
    guest_id, code = assessor(club)
    signups = {s.trialist.name: s.id for s in TrialSignup.query.filter_by(day_id=day_id)}
    acts = {a.title: a.id for a in TrialActivity.query.filter_by(day_id=day_id)}
    return {'id': day_id, 'acts': acts, 'signups': signups, 'guest': f'a{guest_id}', 'code': code,
            'people': {t.name: t.id for t in Trialist.query}, 'coach': f"u{club['coach']}"}


def group_up(club, day, **watch):  # noqa: F811
    data = {'split': 'groups', 'count': '2', 'name_1': 'Red', 'name_2': 'Group 2'}
    for n, signup in enumerate(day['signups'].values()):
        data[f'g_{signup}'] = str(n // 3 + 1)
    club['c']['captain'].post(f"/trials/days/{day['id']}/groups/save", data=data)
    club['c']['captain'].post(f"/trials/days/{day['id']}/groups/save", data=data)  # named once they exist
    club['c']['captain'].post(f"/trials/days/{day['id']}/assessors", data=watch)


def photo(size=(3000, 1500), kind='JPEG'):
    out = io.BytesIO()
    exif = Image.Exif()
    exif[0x0112] = 6            # taken sideways
    exif[0x010F] = 'PhoneMaker'
    Image.new('RGB', size, 'white').save(out, kind, exif=exif)
    out.seek(0)
    return out


def test_groups_by_hand_and_who_watches_whom(app, club, day):  # noqa: F811
    sprint = day['acts']['Sprint']
    group_up(club, day, **{f"w_{day['guest']}_groups": '1', f"w_{day['guest']}_{sprint}": '-1',
                           f"w_{day['coach']}_{sprint}": '0', 'w_a999_groups': '1'})
    row = db.session.get(TrialDay, day['id'])
    assert row.group_name(1) == 'Red' and row.group_name(2) == 'Group 2' and row.group_names == {'1': 'Red'}
    assert {(a.author_key, a.activity_id, a.group) for a in row.assignments} == {
        (day['guest'], None, 1), (day['guest'], sprint, -1), (day['coach'], sprint, 0)}
    page = html(club['c']['captain'].get(f"/trials/days/{day['id']}/groups?tab=assessors"))
    assert 'Guest Gail' in page and 'tr-coach' in page and 'tr-player' not in page

    # The guest is told, and their page opens on that group
    mine = html(club['anon'].get(f"/trials/assess/{day['code']}/days/{day['id']}"))
    assert mine.count("You're watching Red") == 1  # the drill, not the sprint
    assert 'data-view="score" data-group="1"' in mine

    # Fewer groups: nobody is left in, or watching, one that's gone
    group_up(club, day, **{f"w_{day['guest']}_groups": '2'})
    club['c']['captain'].post(f"/trials/days/{day['id']}/groups", data={'count': '1'})
    assert TrialAssignment.query.count() == 0
    assert {s.group for s in TrialSignup.query.filter_by(day_id=day['id'])} == {1}


def pages(text):
    return re.findall(r'<section class="page">.*?</section>', text, re.S)


def test_printed_sheets(app, club, day):  # noqa: F811
    t = db.session.get(Trialist, day['people']['Player 1'])
    t.needs, t.experience = 'SECRETKNEE', 'SECRETPAST'
    db.session.commit()
    url = f"/trials/days/{day['id']}/print"
    # Nobody assigned yet: a sheet each for the drill and the test, for everyone, and one overall
    assert len(pages(html(club['c']['coach'].get(url)))) == 4

    group_up(club, day, **{f"w_{day['guest']}_groups": '1'})
    text = html(club['c']['coach'].get(url))
    drills = pages(html(club['c']['coach'].get(url + '?part=drills')))
    gail, spare = drills[0], drills[1]
    assert 'Break mark' in gail and 'Guest Gail' in gail and 'Red' in gail
    assert 'Player 1' in gail and 'Player 4' not in gail
    assert 'Player 4' in spare and 'Player 1' not in spare and 'Guest Gail' not in spare  # nobody is missed
    assert 'Result (s)' in drills[2] and len(drills) == 4 and not any('Water' in d for d in drills)
    schedule = pages(html(club['c']['coach'].get(url + '?part=schedule')))
    assert len(schedule) == 1 and '10:40' in schedule[0] and 'Water' in schedule[0] and 'Guest Gail' in schedule[0]
    for private in ('SECRET', 'example.com', '07700', day['code'], t.access_code):
        assert private not in text

    # Timing everyone's sprint doesn't mean scoring everyone overall
    group_up(club, day, **{f"w_{day['guest']}_groups": '1', f"w_{day['guest']}_{day['acts']['Sprint']}": '0'})
    overall, = pages(html(club['c']['coach'].get(url + '?part=overall')))
    assert 'Player 1' in overall and 'Player 4' not in overall
    group_up(club, day, **{f"w_{day['guest']}_groups": '1'})

    # A guest gets only their own, with no codes to scan
    own = html(club['anon'].get(f"/trials/assess/{day['code']}/days/{day['id']}/print?for={day['coach']}"))
    assert len(pages(own)) == 4 and 'data:image/png' not in own and 'data:image/png' in text
    assert 'Player 4' not in ''.join(pages(own)[1:])


def test_photo_of_a_sheet_is_kept_and_typed_up_as_the_assessor(app, club, day):  # noqa: F811
    cap, act = club['c']['captain'], day['acts']['Break mark']
    group_up(club, day)
    url = f"/trials/days/{day['id']}/sheets"
    form = html(cap.get(f"{url}?activity={act}&group=1&assessor={day['guest']}"))
    assert re.search(rf'value="{day["guest"]}" selected', form) and f'value="{act}" selected' in form
    cap.post(url, data={'assessor': day['guest'], 'activity': act, 'group': '1', 'photos': (photo(), 'IMG_1.jpg')})
    scan = TrialScan.query.one()
    assert (scan.author_name, scan.uploaded_by, scan.group) == ('Guest Gail', 'tr-captain', 1)
    r = cap.get(f'/trials/sheets/{scan.id}/file')
    kept = Image.open(io.BytesIO(r.data))
    assert r.mimetype == 'image/jpeg' and kept.size == (1100, 2200) and not kept.getexif()

    page = html(cap.get(f'/trials/sheets/{scan.id}'))
    assert f'data-start="note-{act}"' in page and "Guest Gail's sheet" in page
    sam = day['people']['Player 1']
    save = lambda **d: cap.post(f'/trials/sheets/{scan.id}/save', json={'trialist': sam, **d})  # noqa: E731
    assert save(field='drill_note', id=act, value='Good inside breaks').get_json()['ok']
    assert save(field='verdict', value='yes').get_json()['ok']
    assert save(field='verdict', value='perhaps').status_code == 422
    assert save(field='drill_note', id=999, value='x').status_code == 422
    note = TrialDrillNote.query.one()
    assert (note.author_key, note.author_name, note.body) == (day['guest'], 'Guest Gail', 'Good inside breaks')
    # It's the same note she'd have written herself
    assert 'Good inside breaks' in html(club['anon'].get(f"/trials/assess/{day['code']}/days/{day['id']}"))
    assert 'Good inside breaks' not in html(cap.get(f"/trials/days/{day['id']}/assess"))

    cap.post(f'/trials/sheets/{scan.id}', data={'action': 'done'})
    assert 'Typed up' in html(cap.get(url))
    cap.post(f'/trials/sheets/{scan.id}', data={'action': 'delete'})
    assert TrialScan.query.count() == 0 and TrialDrillNote.query.count() == 1
    save_blank = cap.post(f"/trials/days/{day['id']}/assess/save",
                          json={'trialist': sam, 'field': 'drill_note', 'id': act, 'value': ' '})
    assert save_blank.get_json()['ok'] and TrialDrillNote.query.count() == 1


def test_guests_add_photos_and_bad_files_are_refused(app, club, day):  # noqa: F811
    url = f"/trials/assess/{day['code']}/days/{day['id']}/sheets"
    ajax = {'X-Requested-With': 'XMLHttpRequest'}
    r = club['anon'].post(url, data={'photos': (photo((400, 300), 'PNG'), 'a.png'), 'assessor': day['coach']},
                          headers=ajax)
    assert r.get_json() == {'ok': True}
    r = club['anon'].post(url, data={'photos': (io.BytesIO(b'%PDF-1.4 scanned'), 'a.pdf')}, headers=ajax)
    assert r.get_json()['ok'] and {s.author_key for s in TrialScan.query} == {day['guest']}
    for bad in (b'<svg onload="x"/>', b'<html><script>alert(1)</script>', b''):
        r = club['anon'].post(url, data={'photos': (io.BytesIO(bad), 'x.jpg')}, headers=ajax)
        assert r.status_code == 422 and 'JPEG, PNG or PDF' in r.get_json()['message']
    assert TrialScan.query.count() == 2
    pdf = TrialScan.query.filter_by(mime_type='application/pdf').one()
    assert club['anon'].get(f'/trials/sheets/{pdf.id}/file').status_code in (302, 401)
    assert '<iframe' in html(club['c']['coach'].get(f'/trials/sheets/{pdf.id}'))
    club['c']['coach'].post(f"/trials/assessors/{day['guest'][1:]}/access", data={'active': '0'})
    assert club['anon'].post(url, data={'photos': (photo(), 'a.jpg')}).status_code == 404


def test_new_pages_are_for_this_clubs_leaders_only(app, club, day):  # noqa: F811
    club['c']['captain'].post(f"/trials/days/{day['id']}/sheets", data={
        'assessor': day['guest'], 'photos': (photo((40, 30)), 'a.jpg')})
    scan = TrialScan.query.one().id
    from app.models.team_organization import TeamOrganization
    other = TeamOrganization(name='Other', slug='other')
    db.session.add(other)
    db.session.commit()
    rival = stats_data.Client(app, make_user(other, 'rival', 'coach').id, other.id)
    urls = [f"/trials/days/{day['id']}/{p}" for p in ('groups', 'print', 'sheets')] + [
        f'/trials/sheets/{scan}', f'/trials/sheets/{scan}/file']
    for url in urls:
        assert club['c']['coach'].get(url).status_code == 200
        for who in (rival, club['c']['player'], club['c']['stat_taker']):
            assert who.get(url).status_code == 404, url
        assert Anon(app).get(url).status_code in (302, 401)


def test_review_reads_like_the_old_spreadsheet(app, club, day):  # noqa: F811
    act, (one, two) = day['acts']['Break mark'], [day['people'][f'Player {n}'] for n in (1, 2)]

    def guest(trialist, **data):
        club['anon'].post(f"/trials/assess/{day['code']}/days/{day['id']}/save", json={'trialist': trialist, **data})

    def coach(trialist, **data):
        club['c']['coach'].post(f"/trials/days/{day['id']}/assess/save", json={'trialist': trialist, **data})

    guest(one, field='drill_note', id=act, value='Struggled')
    guest(one, field='verdict', value='no')
    guest(two, field='verdict', value='yes')
    coach(two, field='verdict', value='maybe')
    coach(two, field='note', value='Great on D')
    coach(one, field='verdict', value='no')
    coach(one, field='verdict', value=None)
    assert TrialNote.query.count() == 3  # taking a verdict back leaves nothing behind
    cap, review = club['c']['captain'], f"/trials/{club['trial']}/review"
    page = html(cap.get(review + '?view=notes&sort=verdict'))
    assert page.index('Player 2') < page.index('Player 1') < page.index('Player 3')
    assert 'Great on D' in page and '<strong>Break mark:</strong> Struggled' in page and '1 maybe' in page
    assert 'Great on D' in html(cap.get(f'/trials/people/{two}'))

    cap.post(review + '/apply', data={'trialist': [two], 'action': 'tier:1'})
    cap.post(review + '/apply', data={'trialist': [two], 'action': f"invite:{club['days'][2]}"})
    cap.post(f'/trials/people/{two}', data={'action': 'decision', 'tier': '1', 'work_on': 'Tighter match D'})
    cap.post(f'/trials/people/{one}', data={'action': 'decision', 'tier': '9', 'work_on': 'Not for them yet'})
    rows = list(csv.DictReader(io.StringIO(cap.get(review + '.csv?sort=tier').data.decode('utf-8-sig'))))
    assert (rows[0]['Name'], rows[0]['Tier'], rows[0]['Yes'], rows[0]['Maybe']) == ('Player 2', '1', '1', '1')
    assert any(k.endswith(': Guest Gail') and 'NO\nBreak mark: Struggled' in v for r in rows for k, v in r.items())

    # What to work on goes with the invitation; tiers and verdicts never do
    open_up(club)
    seen = {t: html(club['anon'].get(f'/trials/my/{db.session.get(Trialist, t).access_code}')) for t in (one, two)}
    assert 'Tighter match D' in seen[two] and 'Tier' not in seen[two] and 'Great on D' not in seen[two]
    assert 'Not for them yet' not in seen[one]


HEADINGS = ['Your full name:', 'Photo', 'Preferred Name', 'Your email address:', 'Your pronouns', 'Your mobile number',
            'Are you are aged 18 or over?', 'Your gender match:', 'Years Playing',
            'Tell us about your Ultimate career (any significant club or national team experience)',
            'What position are you most comfortable in?', 'Are you trialling for any other teams?', '31/01', 'Asha',
            'Closed trial invite?', 'Notes']


def test_pasting_last_years_sheet(app, club):  # noqa: F811
    people = [
        ['Robin Example', '', 'Rob', 'Robin@Example.com', 'They/them', '07700 900001', 'Yes', 'Female-matching player',
         '15', 'Many years.\nTwo clubs, "Alpha" and Beta', 'Hybrid', 'No', '', 'loved them', 'Y', 'SECRET NOTE'],
        ['Kit Sample', '', 'Biscuit', 'kit@example.com', 'He/him', '#ERROR!', 'Yes', 'Male-matching player',
         '3', 'Uni', 'Handler', '', '', '', 'N', ''],
        ['Noemail Person', '', '', '', '', '', '', 'Male-matching player', '', '', 'Cutter', '', '', '', '', ''],
        ['Typo Person', '', '', 'typo at example', *[''] * 12],
    ]
    out = io.StringIO()
    csv.writer(out, delimiter='\t', lineterminator='\n').writerows(
        [['31/01 Notes'] + [''] * 15, HEADINGS] + people)
    r = club['c']['captain'].post(f"/trials/{club['trial']}/people/add",
                                  data={'people': out.getvalue(), 'days': [club['days'][0]]}, follow_redirects=True)
    assert 'Typo Person' in html(r)
    found = {t.name: t for t in Trialist.query}
    assert set(found) == {'Robin Example', 'Kit Sample (Biscuit)', 'Noemail Person'}
    robin, kit = found['Robin Example'], found['Kit Sample (Biscuit)']
    assert (robin.email, robin.phone, robin.matchup, robin.position) == (
        'robin@example.com', '07700 900001', 'female', 'both')
    assert (kit.phone, kit.matchup, kit.position) == (None, 'male', 'handler')
    assert 'Years Playing: 15' in robin.experience and 'Two clubs, "Alpha" and Beta' in robin.experience
    assert 'SECRET' not in robin.experience and 'loved' not in robin.experience
    # By hand still works, with or without headings
    assert [p['name'] for p in read_people('Name, Email\nA B, a@example.com\nC D')[0]] == ['A B', 'C D']


def test_deleting_the_trial_takes_everything_with_it(app, club, day):  # noqa: F811
    group_up(club, day, **{f"w_{day['guest']}_groups": '1'})
    cap, act = club['c']['captain'], day['acts']['Break mark']
    cap.post(f"/trials/days/{day['id']}/sheets", data={'assessor': day['guest'], 'activity': act,
                                                       'photos': (photo((40, 30)), 'a.jpg')})
    cap.post(f"/trials/days/{day['id']}/assess/save", json={
        'trialist': day['people']['Player 1'], 'field': 'drill_note', 'id': act, 'value': 'x'})
    # Dropping a drill keeps the picture of its sheet
    cap.post(f'/trials/activities/{act}', data={'action': 'delete'})
    assert TrialScan.query.one().activity_id is None and TrialDrillNote.query.count() == 0
    html(cap.get(f'/trials/sheets/{TrialScan.query.one().id}'))
    cap.post(f"/trials/{club['trial']}/delete")
    for model in (Trial, TrialScan, TrialAssignment, TrialResult, TrialScore, TrialNote, Trialist):
        assert model.query.count() == 0
