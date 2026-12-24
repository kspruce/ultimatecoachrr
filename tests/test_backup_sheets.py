"""The spreadsheets a team downloads in case the site goes wrong."""
import io
import zipfile
from datetime import date, timedelta

import pytest
from openpyxl import load_workbook

from app import db
from app.models.player import Player
from app.models.session import Attendance, SessionPlan
from app.models.user import User
from app.utils.backup_sheets import BOOKS, HIDDEN, LEFT_OUT, SHEETS, Data, _columns, make_book, placed
from tests import rich_data, stats_data
from tests.test_trial_stations import day, get  # noqa: F401
from tests.test_trials import club  # noqa: F401


def values(ws):
    return [[c.value for c in row] for row in ws.iter_rows()]


def text_of(wb):
    return '\n'.join(str(c.value) for ws in wb for row in ws.iter_rows() for c in row if c.value is not None)


@pytest.fixture
def teams(app):
    alpha, bravo = rich_data.build(app)
    admin, coach = (User.query.filter_by(username=f'alpha-{r}').one() for r in ('admin', 'coach'))
    return {'alpha': alpha, 'admin': stats_data.Client(app, admin.id, alpha),
            'coach': stats_data.Client(app, coach.id, alpha)}


def test_every_table_has_a_place(app):
    everything = set(db.metadata.tables)
    assert everything - placed() == set(), 'Give these a sheet in BOOKS, or a reason in LEFT_OUT'
    assert placed() - everything == set()
    assert all(LEFT_OUT.values()) and all(s in SHEETS for b in BOOKS for s in b[3] if isinstance(s, str))
    names = [c.name for t in db.metadata.sorted_tables for c in _columns(t)]
    assert not [n for n in names if 'token' in n or 'password' in n or 'secret' in n or 'webhook' in n]
    assert HIDDEN.search('calendar_token') and not HIDDEN.search('jersey_number')


def test_zip_has_every_team_row_and_only_that_team(teams):
    r = teams['admin'].get('/team/settings/data/spreadsheets')
    assert r.status_code == 200 and r.mimetype == 'application/zip'
    z = zipfile.ZipFile(io.BytesIO(r.data))
    assert [n for n in z.namelist() if n.endswith('.xlsx')] == [f'{b[1]}.xlsx' for b in BOOKS]
    assert any(n.startswith('pictures/Drills/') for n in z.namelist())
    everything = ''
    data = Data(teams['alpha'])
    for _, name, _, sheets in BOOKS:
        wb = load_workbook(io.BytesIO(z.read(f'{name}.xlsx')))
        everything += text_of(wb)
        assert wb.sheetnames[0] == 'Read me'
        for table, title in (s for s in sheets if isinstance(s, tuple)):
            assert wb[title].max_row == len(data.rows(table)) + 1, title
    assert 'Alpha Player' in everything and 'alpha side stack' in everything
    for other in ('Bravo Player', 'bravo-admin', 'bravo side stack', 'bravo huck', 'bravo rivals'):
        assert other not in everything
    assert 'scrypt:' not in everything and 'pbkdf2:' not in everything


def test_who_can_download_and_one_at_a_time(teams):
    assert teams['coach'].get('/team/settings/data/spreadsheets').status_code == 403
    assert teams['coach'].get('/team/settings/data/spreadsheets/players').status_code == 403
    assert teams['admin'].get('/team/settings/data/spreadsheets/nope').status_code == 404
    assert 'Download all spreadsheets' in teams['admin'].get('/team/settings/data').get_data(as_text=True)
    r = teams['admin'].get('/team/settings/data/spreadsheets/players')
    assert load_workbook(io.BytesIO(r.data))['Players']['A2'].value.startswith('Alpha Player')


def test_attendance_grid_and_awkward_text(app):
    team = stats_data.build_team()
    players = stats_data.build_players(team, 3)
    players[0].name = '=HYPERLINK("http://x")'
    players[1].name = players[2].name = 'Sam Same'
    players[1].notes = 'bad \x07 character ' + 'x' * 40000
    s = SessionPlan(title='Tuesday', date=date.today() - timedelta(days=1), team_organization_id=team.id)
    db.session.add(s)
    db.session.flush()
    db.session.add(Attendance(session_id=s.id, player_id=players[1].id, status='late', notes='Train',
                              team_organization_id=team.id))
    db.session.commit()
    data = Data(team.id)
    out = io.BytesIO()
    make_book(data, 'training', '').save(out)
    ws = load_workbook(out)['Attendance']
    assert ws['C1'].value == f'{s.date} Tuesday'
    grid = {row[0]: row[2] for row in values(ws)[1:4]}
    assert grid == {'=HYPERLINK("http://x")': None, 'Sam Same': 'late', 'Sam Same (2)': None}
    row = next(r for r in range(2, 5) if ws.cell(r, 3).value == 'late')
    assert ws.cell(row, 3).comment.text == 'Train' and ws.cell(row, 2).value.startswith('=IF(COUNTA')
    out = io.BytesIO()
    make_book(data, 'players', '').save(out)
    ws = load_workbook(out)['Players']
    assert ws['A2'].value == '=HYPERLINK("http://x")' and ws['A2'].data_type == 's'  # text, not a formula
    assert 'cut short' in text_of(load_workbook(out)) and Player.query.count() == 3


def test_an_empty_team_gets_sheets_to_fill_in(app):
    team = stats_data.build_team()
    for key, _, _, _ in BOOKS:
        out = io.BytesIO()
        make_book(Data(team.id), key, '').save(out)
        assert len(load_workbook(out).sheetnames) > 2


def test_trials_book(app, club, day):  # noqa: F811
    c, url = day['c'], day['url']
    row = get(day)
    who, criterion = row.signups[0].trialist, row.trial.criteria[0]
    for field, value in (('score', 4), ('verdict', 'yes'), ('note', 'Quick')):
        c.post(url + '/assess/save', json={'trialist': who.id, 'field': field, 'id': criterion.id, 'value': value})
    game = next(a for a in row.items if a.title == 'Scrim')
    c.post(url + '/groups', data={'split': 'teams', 'count': '4'})
    c.post(f'/trials/activities/{game.id}', data={'kind': 'game', 'title': 'Scrim', 'split': 'teams', 'minutes': '10',
                                                  'pitches': '2', 'rounds': '3', 'filmed': '1'})
    c.post(url + '/assessors', data={f"w_{day['guest']}_teams": '202', f"w_{day['coach']}_{game.id}": 'p1'})
    code, row = who.access_code, get(day)  # as saved by the requests above
    out = io.BytesIO()
    make_book(Data(club['team']), 'trials', '').save(out)
    wb = load_workbook(out)
    scores = values(wb['Scores'])
    assert scores[1][0] == 'P00' and 4 in scores[1] and scores[1][-2:] == ['yes', 'Quick']
    everything = text_of(wb)
    assert code not in everything
    assert 'Pitch 1 (filmed)' in everything
    assert ' v Team ' in everything
    plan = [r[1:] for r in values(wb['Assessor plan'])[1:]]
    assert ['Scrim', 'Pitch 1 (filmed)'] in [r[1:] for r in plan] and ['Scrim teams', 'Team 2'] in [r[1:] for r in plan]
    assert len(values(wb['Groups'])) == 1 + sum(len(d.signups) for d in row.trial.days)
