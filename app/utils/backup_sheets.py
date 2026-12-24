"""The team's data as working spreadsheets, to carry on from if the site is
down or something goes wrong: a zip with an Excel workbook for each area.

Unlike the raw data download (app/utils/team_data.py), names stand in for
ids, statuses are dropdowns, attendance and availability are grids, player
and trial totals are formulas, and sheets have spare rows to add to.

Most sheets are one table with every column shown, so new columns appear by
themselves. A table that isn't placed in BOOKS, merged into another sheet
(JOINED, GRIDS, the hand-made sheets) or left out on purpose (LEFT_OUT) goes
in the last workbook, so new tables are never missed.
"""
import base64
import binascii
import html
import json
import re
import tempfile
import zipfile
from collections import defaultdict
from datetime import date, datetime, time

from openpyxl import Workbook
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from sqlalchemy import select

from app import db
from app.models.schedule import WEEKDAYS
from app.utils.team_data import SECRET_COLUMNS, team_conditions

SPARE_ROWS = 300       # room to add rows, inside every dropdown and formula
CELL_LIMIT = 32000     # Excel's own is 32,767 characters
ATTENDANCE = ['present', 'late', 'absent', 'excused']
REPLIES = ['attending', 'maybe', 'not attending']
PLAYS = ['catch', 'pickup', 'assist', 'hockey assist', 'goal', 'throwaway', 'drop', 'stall', 'block', 'callahan',
         'forced turnover', 'unforced turnover', 'shutdown', 'scored on', 'substitution']

# (key, file name, what it's for, sheets). A sheet is a table's name, or
# (table, sheet name), or the name of a function below that makes it.
BOOKS = [
    ('players', '01 Players and roster', 'Contacts, shirt numbers, squads and the roster for each season.', [
        ('player', 'Players'), ('season_roster', 'Season roster'), ('player_role', 'Roles'),
        ('player_position', 'Role list'), ('squad', 'Squads'), ('season', 'Seasons'),
        ('reserved_number', 'Reserved numbers'), ('line_template', 'Saved lines'),
        ('user', 'Accounts'), ('team_membership', 'Access')]),
    ('training', '02 Training', 'Sessions, who came, who said they would, and the drills.', [
        ('session_plan', 'Sessions'), 'attendance_grid', 'reply_grid', ('session_component', 'Session plans'),
        ('saved_drill', 'Drills'), ('training_schedule', 'Weekly schedule'), 'schedule_grid',
        ('session_template', 'Session templates')]),
    ('games', '03 Tournaments and games', 'Tournaments, availability, squads, games and results.', [
        ('tournament', 'Tournaments'), 'availability_grid', 'picks_grid', ('game', 'Games'), 'game_grid',
        ('game_call_play', 'Call sheets')]),
    ('stats', '04 Stats', 'Every point and play. Add to Points and Plays, and Player totals works itself out.', [
        'player_totals', 'points_sheet', 'plays_sheet', ('pull', 'Pulls'), ('throw', 'Throws'),
        ('cutting_skill', 'Cuts'), ('game_day_player_stats', 'Game Day box scores')]),
    ('playbook', '05 Playbook and theory', 'Plays, formations and theory topics. Drawings come with the full download.', [
        ('play', 'Plays'), ('play_assignment', 'Jobs in each play'), ('formation', 'Formations'),
        ('theory_section', 'Theory sections'), ('theory_topic', 'Theory topics'), ('theory_video', 'Theory videos'),
        ('theory_assignment', 'Topics set'), ('theory_read', 'Topics read'), ('play_to_learn', 'Plays to learn'),
        ('play_learned', 'Plays learned'), ('play_setup', 'Saved set-ups')]),
    ('plan', '06 Season plan', 'The season week by week, phases, milestones and classroom sessions.', [
        ('season_week', 'Weeks'), ('season_phase', 'Phases'), ('season_milestone', 'Milestones'),
        ('classroom_session', 'Classroom'), ('classroom_resource', 'Classroom links'), ('season_page', 'Pages'),
        ('season_plan', 'Plans')]),
    ('fitness', '07 Fitness and programmes', 'Test results, goals, training programmes and what players logged.', [
        ('fitness_record', 'Results'), ('fitness_metric', 'Tests'), ('testing_phase', 'Testing phases'),
        ('fitness_goal', 'Goals'), ('programme', 'Programmes'), ('programme_enrolment', 'Who is on them'),
        ('programme_track', 'Tracks'), ('programme_week', 'Programme weeks'), ('programme_session', 'Programme sessions'),
        ('programme_exercise', 'Exercises'), ('programme_session_log', 'Session log'),
        ('performance_test', 'Programme tests'), ('programme_test_result', 'Programme test results'),
        ('programme_milestone', 'Programme milestones'), ('programme_version', 'Programme versions')]),
    ('development', '08 Player development (private)', 'Feedback, goals, reviews and self-assessments. Coaches only.', [
        ('player_focus', 'Focus areas'), ('player_goal', 'Goals'), ('player_feedback', 'Feedback'),
        ('feedback_reply', 'Feedback replies'), ('player_review', 'Reviews'), ('check_in_request', 'Check-ins'),
        ('self_assessment', 'Self-assessments'), ('self_assessment_score', 'Self-assessment scores'),
        ('rubric_item', 'Self-assessment list')]),
    ('scouting', '09 Clips and scouting', 'Clip links and notes, and scouting reports on opponents.', [
        ('scouting_report', 'Scouting reports'), ('opponent_player', 'Opponents'), ('scouting_clip', 'Scouting clips'),
        ('clip', 'Clips'), ('clip_annotation', 'Clip notes'), ('clip_playlist', 'Playlists'),
        ('clip_playlist_item', 'Clips in playlists'), ('clip_point_segments', 'Point times'),
        ('clip_tag', 'Clip tags'), ('annotation_tag', 'Note tags')]),
    ('trials', '10 Trials (private)', 'Trialists, groups, timetables, assessors and scores. Add scores and Results '
     'works itself out.', [
        'trial_results', 'trial_scores', ('trialist', 'Trialists'), 'trial_groups', 'trial_timetable',
        ('trial_activity', 'Run sheet'), 'trial_plan', ('trial_drill_note', 'Drill notes'),
        ('trial_result', 'Test results'), ('trial_day', 'Dates'), ('trial_criterion', 'What is scored'),
        ('trial_assessor', 'Guest assessors'), ('trial', 'Trials')]),
    ('club', '11 Club and leadership (private)', 'Handbook, leadership board, settings and anything else.', [
        ('handbook_page', 'Handbook'), ('leadership_post', 'Leadership board'), ('leadership_comment', 'Comments'),
        ('team_organization', 'Club'), ('team_settings', 'Settings'), 'the_rest']),
]

# {table: [(header, linking table, its column for this one, its column for the other)]}
JOINED = {
    'session_plan': [('Squads', 'session_plan_squad', 'session_id', 'squad_id')],
    'training_schedule': [('Squads', 'training_schedule_squad', 'schedule_id', 'squad_id')],
    'session_component': [('Plays', 'play_session_component', 'component_id', 'play_id')],
    'line_template': [('Players', 'line_template_player', 'template_id', 'player_id')],
    'play': [('Tags', 'play_tag_association', 'play_id', 'tag_id'), ('Drills', 'play_drill_association', 'play_id', 'drill_id'),
             ('Topics', 'play_topic_association', 'play_id', 'topic_id'), ('Clips', 'play_clip_association', 'play_id', 'clip_id')],
    'theory_topic': [('Tags', 'topic_tag_association', 'topic_id', 'tag_id'),
                     ('Drills', 'topic_drill_association', 'topic_id', 'drill_id'),
                     ('Clips', 'topic_clip_association', 'topic_id', 'clip_id')],
    'clip': [('Players', 'clip_player', 'clip_id', 'player_id'), ('Tags', 'clip_tag_relation', 'clip_id', 'tag_id')],
    'clip_annotation': [('Players', 'annotation_player', 'annotation_id', 'player_id'),
                        ('Tags', 'annotation_tag_relation', 'annotation_id', 'tag_id')],
    'scouting_report': [('Plays to run', 'scouting_report_play', 'scouting_report_id', 'play_id')],
}
# Tables shown by the hand-made sheets
MADE = {'attendance', 'session_rsvp', 'schedule_availability', 'tournament_rsvp', 'game_player', 'point', 'line_up',
        'event', 'game_day_event', 'trial_signup', 'trial_assignment', 'trial_score', 'trial_note',
        'play_tag', 'theory_tag'}  # tags are named on what they tag
LEFT_OUT = {
    'drill_diagram': 'in the pictures folder', 'theory_image': 'in the pictures folder',
    'trial_scan': 'in the pictures folder',
    'drill': 'old drawing tool', 'drill_frame': 'old drawing tool', 'player_point_stats': 'worked out from the plays',
    'invite_token': 'live links', 'team_signup_invite': 'live links', 'player_link_request': 'waiting on the site',
    'user_onboarding': 'how the site is used', 'leadership_read': 'how the site is used',
    'session_reminder': 'how the site is used', 'export_log': 'how the site is used', 'site_settings': "not the team's",
}
HIDDEN = re.compile(r'^id$|^team_organization_id$|^team_id$|^updated_at$|password|token|totp|webhook|join_code|access_code'
                    r'|_hash$|^slug$|^uid$|^source_uid$|^key$|_key$|snapshot|summary_keys|^is_(super)?admin|^is_demo$|_discord_id$'
                    r'|^discord_(id|.*_id|week_posted_on)$')
HIDDEN_IN = {'play_setup': {'state_json', 'image_data'}, 'user': {'role'}, 'trial_activity': {'fixtures'},
             'trial_day': {'group_names'}, 'drill_diagram': {'image_data', 'svg_data', 'editor_json'},
             'theory_image': {'data'}, 'trial_scan': {'data'}, 'drill_frame': {'elements'}}
# Only these say when they were written; elsewhere it's clutter
DATED = {'player_feedback', 'feedback_reply', 'player_review', 'player_goal', 'player_focus', 'leadership_post',
         'leadership_comment', 'self_assessment', 'clip', 'clip_annotation', 'trialist'}
HEADERS = {('trialist', 'bib'): 'Shirt number', ('trialist', 'matchup'): 'FMP / MMP', ('season', 'year'): 'Season',
           ('trial_result', 'value'): 'Result', ('trial_drill_note', 'body'): 'Notes', ('fitness_record', 'value'): 'Result'}
CHOICES = {
    ('player', 'line_preference'): ['O-line', 'D-line', 'both'], ('player', 'position'): ['handler', 'cutter', 'hybrid'],
    ('season_roster', 'status'): ['active', 'injured', 'left'], ('session_plan', 'status'): ['scheduled', 'cancelled'],
    ('session_component', 'component_type'): ['warmup', 'drill', 'scrimmage', 'cooldown', 'discussion', 'water'],
    ('pull', 'result'): ['caught', 'landed', 'out', 'brick', 'dropped'],
    ('trialist', 'outcome'): ['offer', 'maybe', 'no'], ('trialist', 'matchup'): ['FMP', 'MMP'],
    ('trial_activity', 'kind'): ['drill', 'game', 'test', 'warmup', 'talk', 'break', 'stations'],
    ('programme_session_log', 'status'): ['completed', 'partial', 'skipped'],
}


class Data:
    """The team's rows, read once each, and a readable name for any of them."""

    def __init__(self, team_id):
        self.team_id = team_id
        self.tables = db.metadata.tables
        self.conditions = {t.name: c for t, c in team_conditions(team_id).items()}
        membership = self.tables['team_membership']
        self.conditions['user'] = self.tables['user'].c.id.in_(
            select(membership.c.user_id).where(membership.c.team_organization_id == team_id))
        self._rows, self._names, self._elsewhere = {}, {}, {}

    def rows(self, name):
        if name not in self._rows:
            table = self.tables[name]
            skip = SECRET_COLUMNS.get(name, set()) | (HIDDEN_IN.get(name, set()) - {'fixtures', 'group_names'})
            query = select(*[c for c in table.c if c.name not in skip])
            if name in self.conditions:
                query = query.where(self.conditions[name])
            else:
                query = query.where(db.false())
            order = [table.c[c] for c in ORDER.get(name, ('id',)) if c in table.c] or list(table.primary_key)
            self._rows[name] = [dict(r) for r in db.session.execute(query.order_by(*order)).mappings()]
        return self._rows[name]

    def names(self, name):
        """{id: a name no other row of the table has}, in order."""
        if name not in self._names:
            self._names[name] = {}  # in case two tables point at each other
            found, used = {}, defaultdict(int)
            for row in self.rows(name):
                text = str(self._describe(name, row)).strip()[:120] or f'{name} {row["id"]}'
                used[text] += 1
                found[row['id']] = text if used[text] == 1 else f'{text} ({used[text]})'
            self._names[name] = found
        return self._names[name]

    def name(self, table, row_id):
        if row_id is None:
            return None
        known = self.names(table)
        if row_id in known:
            return known[row_id]
        if (table, row_id) not in self._elsewhere:  # someone who has left, or something shared between teams
            t = self.tables[table]
            column = next((t.c[c] for c in ('username', 'name', 'title') if c in t.c), t.c.id)
            self._elsewhere[(table, row_id)] = db.session.execute(select(column).where(t.c.id == row_id)).scalar()
        return self._elsewhere[(table, row_id)]

    def _describe(self, name, row):
        if name in DESCRIBE:
            return DESCRIBE[name](self, row)
        return next((row[c] for c in ('name', 'title', 'username', 'label') if row.get(c)), f"{name.replace('_', ' ')} {row['id']}")

    def players(self):
        """Players' ids: the current team first, then those who've left."""
        rows = sorted(self.rows('player'), key=lambda p: (p['active'] is False, (p['name'] or '').lower()))
        return [p['id'] for p in rows]


ORDER = {'session_plan': ('date', 'start_time', 'id'), 'tournament': ('start_date', 'id'), 'game': ('date', 'start_time', 'id'),
         'player': ('name', 'id'), 'saved_drill': ('title', 'id'), 'point': ('game_id', 'point_number'),
         'game_day_event': ('point_id', 'sequence', 'id'), 'session_component': ('session_id', 'order', 'id'),
         'season_week': ('plan_id', 'week_number'), 'season_phase': ('plan_id', 'number'), 'trialist': ('trial_id', 'name'),
         'trial_day': ('date', 'id'), 'trial_activity': ('day_id', 'position', 'id'),
         'trial_criterion': ('trial_id', 'position', 'id'), 'fitness_record': ('date_recorded', 'id'),
         'programme_session': ('week_id', 'position'), 'programme_exercise': ('session_id', 'position'),
         'handbook_page': ('section', 'position'), 'theory_topic': ('section_id', 'order', 'id')}


def _on(day, text):
    return f'{day:%Y-%m-%d} {text or ""}' if day else text


def _short(text):
    return re.sub(r'\s+', ' ', text or '')[:60]


DESCRIBE = {
    'game': lambda d, r: _on(r['date'], f"v {r['opponent']}"),
    'point': lambda d, r: f"{d.name('game', r['game_id'])}, point {r['point_number']}",
    'session_plan': lambda d, r: _on(r['date'], r['title']),
    'session_component': lambda d, r: f"{d.name('session_plan', r['session_id'])}: {r['title'] or r['component_type']}",
    'season': lambda d, r: f"Season {r['year']}",
    'season_roster': lambda d, r: f"{d.name('player', r['player_id'])}, {d.name('season', r['season_id'])}",
    'season_plan': lambda d, r: r['title'] or r['season'],
    'season_phase': lambda d, r: f"Phase {r['number']}: {r['name'] or ''}".rstrip(': '),
    'season_week': lambda d, r: f"Week {r['week_number']}",
    'clip': lambda d, r: r['title'] or f"Clip {r['id']}",
    'clip_annotation': lambda d, r: f"{d.name('clip', r['clip_id'])}: {_short(r['title'] or r['notes']) or r['id']}",
    'scouting_report': lambda d, r: r['team_name'],
    'opponent_player': lambda d, r: f"{r['name'] or '?'} ({d.name('scouting_report', r['scouting_report_id'])})",
    'player_feedback': lambda d, r: f"{d.name('player', r['player_id'])}: {_short(r['content'])}",
    'self_assessment': lambda d, r: f"{d.name('player', r['player_id'])}: {r['title'] or _on(r['created_at'], '')}",
    'rubric_item': lambda d, r: r['text'],
    'leadership_post': lambda d, r: r['title'] or _short(r['body']) or f"Post {r['id']}",
    'programme_version': lambda d, r: f"{d.name('programme', r['programme_id'])} v{r['number']}",
    'programme_enrolment': lambda d, r: f"{d.name('player', r['player_id'])}: {d.name('programme', r['programme_id'])}",
    'programme_track': lambda d, r: f"{d.name('programme_version', r['version_id'])}, {r['name']}",
    'programme_week': lambda d, r: f"{d.name('programme_track', r['track_id'])}, {r['title'] or 'week ' + str(r['position'])}",
    'programme_session': lambda d, r: f"{d.name('programme_week', r['week_id'])}: {r['title']}",
    'trial_day': lambda d, r: _on(r['date'], d.name('trial', r['trial_id'])),
    'trial_activity': lambda d, r: f"{d.name('trial_day', r['day_id'])}: {r['title'] or d.name('saved_drill', r['saved_drill_id'])}",
}


# ── Writing sheets ─────────────────────────────────────────────────────────

INK, HEAD, NOTE = '6B1E2E', PatternFill('solid', fgColor='F3EEE6'), Font(name='Calibri', italic=True, color='666666')
BOLD, TOP = Font(name='Calibri', bold=True), Alignment(wrap_text=True, vertical='top')
LEFT = Alignment(horizontal='left', vertical='top')  # so numbers don't run into the next column


def _plain(value):
    """A value as a cell shows it."""
    if isinstance(value, bool):
        return 'Yes' if value else 'No'
    if isinstance(value, datetime):
        return value.replace(microsecond=0, tzinfo=None)
    if isinstance(value, (dict, list)):
        if not value:
            return None
        flat = value if isinstance(value, list) else [f'{k}: {v}' for k, v in value.items()]
        nested = isinstance(value, list) and any(isinstance(v, (dict, list)) for v in value) or (
            isinstance(value, dict) and any(isinstance(v, (dict, list)) for v in value.values()))
        return json.dumps(value, ensure_ascii=False) if nested else ', '.join(str(v) for v in flat)
    if isinstance(value, str):
        value = ILLEGAL_CHARACTERS_RE.sub('', value)
        if re.match(r'\s*<(p|h\d|div|ul|ol|table|section|blockquote)\b', value):
            value = re.sub(r'(?i)<br\s*/?>|</(p|h\d|li|tr|div)>', '\n', re.sub(r'(?i)<li[^>]*>', '- ', value))
            value = re.sub(r'\n\s*\n+', '\n\n', html.unescape(re.sub(r'<[^>]+>', '', value))).strip()
        if len(value) > CELL_LIMIT:
            value = value[:CELL_LIMIT] + ' ... (cut short: the rest is in the raw data download)'
        return value or None
    return value


def _sum(ws, row, column, formula):
    cell = ws.cell(row=row, column=column, value='=' + formula)
    cell.alignment = LEFT
    return cell


def _put(ws, row, column, value, style=None):
    value = _plain(value)
    if value is None and style is None:
        return None
    cell = ws.cell(row=row, column=column, value=value)
    if isinstance(value, str):
        cell.data_type = 's'  # what people typed is never run as a formula
    else:
        cell.alignment = LEFT
    if isinstance(value, datetime):
        cell.number_format = 'yyyy-mm-dd hh:mm'
    elif isinstance(value, date):
        cell.number_format = 'yyyy-mm-dd'
    elif isinstance(value, time):
        cell.number_format = 'hh:mm'
    if style:
        cell.font = style
    return cell


class Book:
    def __init__(self, data, key, name, about):
        self.data, self.key, self.name, self.about = data, key, name, about
        self.wb = Workbook()
        self.front = self.wb.active
        self.front.title = 'Read me'
        self.lists, self.contents = {}, []

    def sheet(self, title, about=''):
        ws = self.wb.create_sheet(title[:31])
        self.contents.append((ws.title, about))
        ws.page_setup.orientation, ws.page_setup.paperSize = 'landscape', 9
        ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        return ws

    def heading(self, ws, headers, row=1, freeze='B2'):
        for column, text in enumerate(headers, start=1):
            cell = _put(ws, row, column, text)
            if cell is not None:
                cell.font, cell.fill, cell.alignment = BOLD, HEAD, TOP
        ws.freeze_panes, ws.print_title_rows = freeze, f'1:{row}'

    def options(self, name, values):
        """A named column on the Lists sheet, for dropdowns: its range."""
        if name not in self.lists:
            self.lists[name] = (len(self.lists) + 1, list(values))
        column, values = self.lists[name]
        letter = get_column_letter(column)
        return f"Lists!${letter}$2:${letter}${len(values) + 1 + SPARE_ROWS}"

    def dropdown(self, ws, cells, name, values):
        check = DataValidation(type='list', formula1='=' + self.options(name, values), allow_blank=True)
        check.showErrorMessage = False  # suggestions: anything else can be typed too
        check.add(cells)
        ws.add_data_validation(check)

    def names_dropdown(self, ws, cells, table):
        names = self.data.names(table)
        ordered = [names[i] for i in self.data.players()] if table == 'player' else list(names.values())
        self.dropdown(ws, cells, _title(table), ordered)

    def finish(self, made):
        if self.lists:
            ws = self.wb.create_sheet('Lists')
            self.contents.append(('Lists', 'What the dropdowns offer. Add new names at the bottom of a column.'))
            for name, (column, values) in self.lists.items():
                cell = _put(ws, 1, column, name)
                cell.font, cell.fill = BOLD, HEAD
                ws.column_dimensions[get_column_letter(column)].width = 28
                for row, value in enumerate(values, start=2):
                    _put(ws, row, column, value)
            ws.freeze_panes = 'A2'
        ws = self.front
        _put(ws, 1, 1, self.name[3:], Font(name='Calibri', bold=True, size=16, color=INK))
        for row, text in enumerate((self.about, made), start=2):
            _put(ws, row, 1, text)
        _put(ws, 5, 1, 'Sheet', BOLD)
        _put(ws, 5, 2, "What's on it", BOLD)
        for row, (title, about) in enumerate(self.contents, start=6):
            cell = _put(ws, row, 1, title)
            cell.hyperlink = f"#'{title}'!A1"
            cell.font = Font(name='Calibri', underline='single', color=INK)
            _put(ws, row, 2, about)
        ws.column_dimensions['A'].width, ws.column_dimensions['B'].width = 32, 90
        ws.page_setup.orientation, ws.page_setup.fitToHeight = 'landscape', 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True


def _title(table):
    return table.replace('_', ' ').capitalize()


def _header(table, column):
    if (table, column.name) in HEADERS:
        return HEADERS[(table, column.name)]
    text = re.sub(r'_(id|md|markdown|html|json)$', '', column.name)
    return {'created_at': 'Added', 'gender_match': 'FMP / MMP'}.get(column.name, text.replace('_', ' ').strip().capitalize())


def _columns(table):
    """A table's columns as people should see them."""
    skip = SECRET_COLUMNS.get(table.name, set()) | HIDDEN_IN.get(table.name, set())
    return [c for c in table.c if c.name not in skip and not HIDDEN.search(c.name)
            and (c.name != 'created_at' or table.name in DATED)]


def table_sheet(book, name, title, about=''):
    """A whole table: names for ids, dropdowns, and room to add."""
    data, table = book.data, book.data.tables[name]
    columns, rows = _columns(table), data.rows(name)
    if rows:  # columns nobody has used go last
        columns.sort(key=lambda c: all(row[c.name] in (None, '', [], {}) for row in rows))
    links = {c.name: next(iter(c.foreign_keys)).column.table.name for c in columns if c.foreign_keys}
    joined = []
    for header, link, mine, theirs in JOINED.get(name, []):
        other = next(iter(data.tables[link].c[theirs].foreign_keys)).column.table.name
        found = defaultdict(list)
        for row in data.rows(link):
            found[row[mine]].append(str(data.name(other, row[theirs])))
        joined.append((header, found))
    ws = book.sheet(title, about or (f"{len(rows)} row{'' if len(rows) == 1 else 's'}" if rows else 'Nothing yet: ready to fill in'))
    headers = [_header(name, c) for c in columns]
    book.heading(ws, headers + [h for h, _ in joined])
    widths = [len(h) + 2 for h in headers] + [24] * len(joined)
    for number, row in enumerate(rows, start=2):
        tall = 1
        for position, column in enumerate(columns, start=1):
            value = row[column.name]
            if column.name in links:
                value = data.name(links[column.name], value)
            elif (name, column.name) == ('trialist', 'matchup'):
                value = {'female': 'FMP', 'male': 'MMP'}.get(value, value)
            elif (name, column.name) == ('training_schedule', 'weekday') and value is not None:
                value = WEEKDAYS[value]
            cell = _put(ws, number, position, value)
            if cell is not None:
                text = str(cell.value)
                widths[position - 1] = max(widths[position - 1], min(50, max(map(len, text.split('\n'))) + 2))
                if len(text) > 48 or '\n' in text:
                    cell.alignment = TOP
                    tall = max(tall, sum(1 + len(line) // 48 for line in text.split('\n')))
        for position, (_, found) in enumerate(joined, start=len(columns) + 1):
            _put(ws, number, position, ', '.join(found.get(row['id'], [])))
        if tall > 1:
            ws.row_dimensions[number].height = min(tall * 15, 150)
    last = len(rows) + 1 + SPARE_ROWS
    for position, column in enumerate(columns, start=1):
        letter = get_column_letter(position)
        ws.column_dimensions[letter].width = widths[position - 1]
        cells = f'{letter}2:{letter}{last}'
        if column.name in links:
            book.names_dropdown(ws, cells, links[column.name])
        elif (name, column.name) in CHOICES:
            book.dropdown(ws, cells, f'{title}: {headers[position - 1]}', CHOICES[(name, column.name)])
        elif isinstance(column.type, db.Boolean):
            book.dropdown(ws, cells, 'Yes / No', ['Yes', 'No'])
    for position in range(len(columns) + 1, len(columns) + len(joined) + 1):
        ws.column_dimensions[get_column_letter(position)].width = 28
    if rows:
        ws.auto_filter.ref = f'A1:{get_column_letter(len(columns) + len(joined))}{len(rows) + 1}'
    return ws


# ── Grids: players down the side, sessions or games along the top ──────────

def _grid(book, title, about, table, along, link, column, choices, total=None, upcoming=None):
    """`total`: (header, values that count, of which values). A cell's note
    is what the player wrote with their answer."""
    data = book.data
    ws, tops, marks = book.sheet(title, about), data.rows(along), {}
    for row in data.rows(table):
        marks[(row['player_id'], row[link])] = row
    people = [p for p in data.players()]
    names, heads = data.names('player'), data.names(along)
    first = 3 if total else 2
    book.heading(ws, ['Player'] + ([total[0]] if total else []) + [heads[t['id']] for t in tops],
                 freeze=f'{get_column_letter(first)}2')
    ws.row_dimensions[1].height = 75
    ws.column_dimensions['A'].width = 24
    spare = 20
    end = get_column_letter(max(first, first + len(tops) + spare - 1))
    for number, player_id in enumerate(people, start=2):
        _put(ws, number, 1, names[player_id])
        for position, top in enumerate(tops, start=first):
            row = marks.get((player_id, top['id']))
            if row is None:
                continue
            value = 'x' if column is None else row[column]
            cell = _put(ws, number, position, value.replace('_', ' ') if value else None)
            note = _plain(row.get('notes'))
            if note:
                cell = cell or ws.cell(row=number, column=position)
                cell.comment = Comment(str(note)[:2000], 'Ultimate Coach')
    last = len(people) + 16
    if total:
        letter = get_column_letter(first)
        for number in range(2, last + 1):
            span = f'${letter}{number}:${end}{number}'
            count = '+'.join(f'COUNTIF({span},"{v}")' for v in total[1])
            cell = _sum(ws, number, 2, f'IF(COUNTA({span})=0,"",({count})/COUNTA({span}))'
                           if total[2] else f'IF(COUNTA({span})=0,"",{count})')
            if total[2]:
                cell.number_format = '0%'
    foot = last + 1
    ws.print_area = f'A1:{get_column_letter(first + len(tops) + 1)}{last + 3}'
    for value in choices[:3] if column else ['x']:  # how many said each, under each session
        _put(ws, foot, 1, f'Total {value}' if column else 'Total', BOLD)
        for position in range(first, first + len(tops) + spare):
            letter = get_column_letter(position)
            _sum(ws, foot, position, f'IF(COUNTA({letter}2:{letter}{last})=0,"",COUNTIF({letter}2:{letter}{last},"{value}"))')
        foot += 1
    for position in range(first, first + len(tops) + spare):
        ws.column_dimensions[get_column_letter(position)].width = 14
    book.dropdown(ws, f'{get_column_letter(first)}2:{end}{last}', f'{title}: choices', choices)
    book.names_dropdown(ws, f'A{len(people) + 2}:A{last}', 'player')
    return ws


def attendance_grid(book):
    _grid(book, 'Attendance', 'Who came to each session. New session: type it at the top of the next column.',
          'attendance', 'session_plan', 'session_id', 'status', ATTENDANCE, ('Came', ('present', 'late'), True))


def reply_grid(book):
    _grid(book, 'Replies', 'Who said they were coming. Notes on a cell are what they wrote.',
          'session_rsvp', 'session_plan', 'session_id', 'status', REPLIES)


def schedule_grid(book):
    _grid(book, 'Usual availability', "What players said about each weekly session.",
          'schedule_availability', 'training_schedule', 'schedule_id', 'status', REPLIES)


def availability_grid(book):
    _grid(book, 'Availability', "Players' replies for each tournament.", 'tournament_rsvp', 'tournament',
          'tournament_id', 'status', REPLIES)


def picks_grid(book):
    _grid(book, 'Squad picks', 'Who is picked for each tournament.', 'tournament_rsvp', 'tournament',
          'tournament_id', 'selection', ['picked', 'reserve', 'not picked'])


def game_grid(book):
    _grid(book, 'Game squads', 'An x for everyone in the squad for a game.', 'game_player', 'game', 'game_id', None,
          ['x'], ('Games', ('x',), False))


# ── Stats ──────────────────────────────────────────────────────────────────

def _spans(book, sheet):
    """{header: absolute range} of a sheet's columns, spare rows included."""
    ws = book.wb[sheet]
    last = ws.max_row + SPARE_ROWS * 4
    return {cell.value: f"'{sheet}'!${cell.column_letter}$2:${cell.column_letter}${last}" for cell in ws[1]}


def _add_dropdowns(book, ws, headers, rows, spec):
    last = rows + 1 + SPARE_ROWS * 4
    for header, (kind, values) in spec.items():
        letter = get_column_letter(headers.index(header) + 1)
        cells = f'{letter}2:{letter}{last}'
        if kind == 'names':
            book.names_dropdown(ws, cells, values)
        else:
            book.dropdown(ws, cells, header if len(values) != 2 or values != ['Yes', 'No'] else 'Yes / No', values)


def points_sheet(book):
    data = book.data
    on = defaultdict(list)
    for row in data.rows('line_up'):
        on[row['point_id']].append(data.name('player', row['player_id']))
    most = max([7] + [len(v) for v in on.values()])
    line = [f'Player {n}' for n in range(1, most + 1)]
    other = [c for c in _columns(data.tables['point']) if c.name not in ('game_id', 'point_number')]
    headers = ['Point', 'Game', 'Number'] + [_header('point', c) for c in other] + line
    ws = book.sheet('Points', 'One row a point: score, line and who was on.')
    book.heading(ws, headers)
    order = {game: n for n, game in enumerate(data.names('game'))}
    rows = sorted(data.rows('point'), key=lambda p: (order.get(p['game_id'], -1), p['point_number']))
    for number, row in enumerate(rows, start=2):
        cells = [data.name('point', row['id']), data.name('game', row['game_id']), row['point_number']] + [
            data.name('play', row[c.name]) if c.name == 'called_play_id' else row[c.name] for c in other] + on[row['id']]
        for column, value in enumerate(cells, start=1):
            _put(ws, number, column, value)
    for column, header in enumerate(headers, start=1):
        ws.column_dimensions[get_column_letter(column)].width = {'Point': 36, 'Game': 28}.get(header, 16)
    _add_dropdowns(book, ws, headers, len(rows), {
        'Game': ('names', 'game'), 'Our line type': ('values', ['O-line', 'D-line']),
        'Point outcome': ('values', ['scored', 'conceded']), 'Gender ratio': ('values', ['4-3', '3-4']),
        'Called play': ('names', 'play'), **{p: ('names', 'player') for p in line}})


def plays_sheet(book):
    """Full stats and Game Day taps together. Where a point has both, the
    full stats count, as on the site (app/stats/players.py)."""
    data = book.data
    events, taps = data.rows('event'), data.rows('game_day_event')
    full = {e['point_id'] for e in events if e['event_type'] != 'substitution'}
    order = {point: n for n, point in enumerate(data.names('point'))}
    headers = ['Point', 'Play', 'Player', 'To', 'Counts', 'Opponent', 'Seconds', 'Up the pitch (m)', 'Across (m)',
               'Pull', 'Hang time (s)', 'Taken with']
    lines = [(e['point_id'], [e['event_type'], data.name('player', e['player_id']), data.name('player', e['receiver_id']),
                              'Yes', bool(e['is_opponent']), e['timestamp'], e['field_position_x'],
                              e['field_position_y'], None, None, 'Stats']) for e in events]
    lines += [(t['point_id'], [{'score': 'goal'}.get(t['event_type'], t['event_type']), data.name('player', t['player_id']),
                               None, 'No' if t['point_id'] in full else 'Yes', None, None, None, None, t['event_result'],
                               t['hang_time'], 'Game Day']) for t in taps]
    ws = book.sheet('Plays', 'One row a play, in order. Pick the point, the play and the player.')
    book.heading(ws, headers)
    lines.sort(key=lambda line: order.get(line[0], -1))
    for number, (point, cells) in enumerate(lines, start=2):
        for column, value in enumerate([data.name('point', point), str(cells[0]).replace('_', ' '), *cells[1:]], start=1):
            _put(ws, number, column, value)
    for column, header in enumerate(headers, start=1):
        ws.column_dimensions[get_column_letter(column)].width = {'Point': 36, 'Player': 22, 'To': 22}.get(header, 14)
    _add_dropdowns(book, ws, headers, len(lines), {
        'Point': ('names', 'point'), 'Play': ('values', PLAYS + ['pull']), 'Player': ('names', 'player'),
        'To': ('names', 'player'), 'Counts': ('values', ['Yes', 'No']), 'Opponent': ('values', ['Yes', 'No'])})


def player_totals(book):
    book.sheet('Player totals', 'Worked out from Points and Plays, including anything you add.')
    book.after.append(_fill_totals)


def _fill_totals(book):
    data, ws = book.data, book.wb['Player totals']
    plays, points = _spans(book, 'Plays'), _spans(book, 'Points')
    line = [points[h] for h in points if str(h).startswith('Player ')]
    whole = f"{line[0].split(':')[0]}:{line[-1].split(':')[1]}"
    book.heading(ws, ['Player', 'Points played', 'Goals', 'Assists', 'Blocks', 'Turnovers', '+/-'])

    def count(row, *kinds):
        return '+'.join(f'COUNTIFS({plays["Player"]},$A{row},{plays["Play"]},"{k}",{plays["Counts"]},"<>No")' for k in kinds)
    names = [data.names('player')[p] for p in data.players()]
    for row in range(2, len(names) + 32):
        if row - 2 < len(names):
            _put(ws, row, 1, names[row - 2])
        cells = [f'COUNTIF({whole},$A{row})', count(row, 'goal', 'callahan'), count(row, 'assist'),
                 count(row, 'block', 'callahan'), count(row, 'throwaway', 'drop', 'stall'), f'C{row}+D{row}+E{row}-F{row}']
        for column, formula in enumerate(cells, start=2):
            _sum(ws, row, column, f'IF($A{row}="","",{formula})')
    book.names_dropdown(ws, f'A{len(names) + 2}:A{len(names) + 31}', 'player')
    ws.column_dimensions['A'].width = 24
    for letter in 'BCDEFG':
        ws.column_dimensions[letter].width = 13


# ── Trials ─────────────────────────────────────────────────────────────────

def _days(book):
    from app.models.trial import TrialDay
    return (TrialDay.query.filter_by(team_organization_id=book.data.team_id).order_by(TrialDay.date, TrialDay.id).all())


def trial_scores(book):
    """One row for each trialist, date and assessor, a column for each thing scored."""
    from app.utils.trials import STARTER_CRITERIA
    data = book.data
    marks = list(dict.fromkeys(c['name'] for c in data.rows('trial_criterion'))) or [n for n, _ in STARTER_CRITERIA]
    named = {c['id']: c['name'] for c in data.rows('trial_criterion')}
    lines = {}

    def line(row):
        key = (row['trialist_id'], row['day_id'], row['author_key'])
        return lines.setdefault(key, {'who': row['author_name']})
    for row in data.rows('trial_score'):
        line(row)[named.get(row['criterion_id'])] = row['score']
    for row in data.rows('trial_note'):
        line(row).update({'Standout': 'Yes' if row['standout'] else None, 'Verdict': row['verdict'], 'Notes': row['body']})
    headers = ['Trialist', 'Date', 'Assessor'] + marks + ['Standout', 'Verdict', 'Notes']
    ws = book.sheet('Scores', 'One row for each person an assessor watched on a date. Scores are 1 to 5.')
    book.heading(ws, headers, freeze='D2')
    order = {t: n for n, t in enumerate(data.names('trialist'))}
    for number, ((trialist, day, _), found) in enumerate(
            sorted(lines.items(), key=lambda kv: (order.get(kv[0][0], -1), kv[0][1], str(kv[1]['who']))), start=2):
        for column, value in enumerate([data.name('trialist', trialist), data.name('trial_day', day), found['who']]
                                       + [found.get(h) for h in headers[3:]], start=1):
            _put(ws, number, column, value)
    for column, header in enumerate(headers, start=1):
        ws.column_dimensions[get_column_letter(column)].width = {
            'Trialist': 26, 'Date': 28, 'Assessor': 20, 'Notes': 60}.get(header, 14)
    _add_dropdowns(book, ws, headers, len(lines), {
        'Trialist': ('names', 'trialist'), 'Date': ('names', 'trial_day'),
        **{m: ('values', [1, 2, 3, 4, 5]) for m in marks},
        'Standout': ('values', ['Yes', 'No']), 'Verdict': ('values', ['yes', 'maybe', 'no'])})


def trial_results(book):
    book.sheet('Results', 'Averages and verdicts for each trialist, worked out from Scores.')
    book.after.append(_fill_results)


def _fill_results(book):
    """The overall is the average of the averages, as on the Review page."""
    data, ws, spans = book.data, book.wb['Results'], _spans(book, 'Scores')
    marks = [h for h in list(spans)[3:-3]]
    headers = ['Trialist', 'Overall'] + marks + ['Times watched', 'Standouts', 'Yes', 'Maybe', 'No']
    book.heading(ws, headers)
    names = list(data.names('trialist').values())
    who, first, last = spans['Trialist'], 'C', get_column_letter(max(3, 2 + len(marks)))
    for row in range(2, len(names) + 62):
        if row - 2 < len(names):
            _put(ws, row, 1, names[row - 2])
        cells = ([f'IFERROR(AVERAGE({first}{row}:{last}{row}),"")' if marks else '""']
                 + [f'IFERROR(AVERAGEIFS({spans[m]},{who},$A{row}),"")' for m in marks]
                 + [f'COUNTIF({who},$A{row})', f'COUNTIFS({who},$A{row},{spans["Standout"]},"Yes")']
                 + [f'COUNTIFS({who},$A{row},{spans["Verdict"]},"{v}")' for v in ('yes', 'maybe', 'no')])
        for column, formula in enumerate(cells, start=2):
            cell = _sum(ws, row, column, f'IF($A{row}="","",{formula})')
            if column <= 2 + len(marks):
                cell.number_format = '0.00'
    book.names_dropdown(ws, f'A{len(names) + 2}:A{len(names) + 61}', 'trialist')
    ws.column_dimensions['A'].width = 26
    for column in range(2, len(headers) + 1):
        ws.column_dimensions[get_column_letter(column)].width = 14


def trial_groups(book):
    data = book.data
    headers = ['Trialist', 'Shirt number', 'FMP / MMP', 'Date', 'Reply', 'Here', 'Group', 'FMP / MMP group',
               'Scrim team', 'Mini team']
    ws = book.sheet('Groups', "Who's coming on each date, who turned up, and their groups and teams.")
    book.heading(ws, headers)
    number = 1
    for day in _days(book):
        for s in sorted(day.signups, key=lambda s: (s.group or 999, s.trialist.name.lower())):
            number += 1
            groups = [day.group_name(g) if g else None for g in (s.group, s.match_group, s.team, s.mini_team)]
            for column, value in enumerate([
                    data.name('trialist', s.trialist_id), s.trialist.shirt,
                    {'female': 'FMP', 'male': 'MMP'}.get(s.trialist.matchup), data.name('trial_day', day.id), s.status.replace('_', ' '),
                    bool(s.attended), *groups], start=1):
                _put(ws, number, column, value)
    for column, header in enumerate(headers, start=1):
        ws.column_dimensions[get_column_letter(column)].width = {'Trialist': 26, 'Date': 28}.get(header, 16)
    _add_dropdowns(book, ws, headers, number - 1, {
        'Trialist': ('names', 'trialist'), 'Date': ('names', 'trial_day'), 'Here': ('values', ['Yes', 'No']),
        'FMP / MMP': ('values', ['FMP', 'MMP']), 'Reply': ('values', ['going', 'invited', 'not going'])})


def trial_timetable(book):
    """Each date's times, and who is where at stations and on pitches."""
    ws, data, row = book.sheet('Timetable', 'Start times, station rotations and games, date by date.'), book.data, 1
    ws.column_dimensions['A'].width = 12
    for column in range(2, 16):
        ws.column_dimensions[get_column_letter(column)].width = 24

    def write(cells, style=None, column=1):
        nonlocal row
        for position, value in enumerate(cells, start=column):
            _put(ws, row, position, value, style if value is not None else None)
        row += 1
    for day in _days(book):
        write([' · '.join(filter(None, (data.name('trial_day', day.id), day.location)))], Font(name='Calibri', bold=True, size=13, color=INK))
        for at, item in day.run_sheet:
            write([at, item.title, f'{item.total_minutes} min' if item.total_minutes else None], BOLD)
            if item.is_block and item.stations:
                write(['Time'] + [s.title for s in item.stations], NOTE, 2)
                for start, turns in day.turns(item):
                    write([start] + [', '.join(day.group_name(g) for g in groups) or '-' for _, groups in turns], None, 2)
            elif item.has_games:
                rounds = day.rounds_of(item)
                rests = ['Resting'] if any(resting for _, _, resting in rounds) else []
                write(['Time'] + [item.pitch_name(p) for p in range(1, item.pitches + 1)] + rests, NOTE, 2)
                for start, games, resting in rounds:
                    found = {p: f'{day.group_name(a)} v {day.group_name(b)}' for p, a, b in games}
                    write([start] + [found.get(p, '-') for p in range(1, item.pitches + 1)]
                          + [', '.join(day.group_name(t) for t in resting)], None, 2)
        row += 1


def trial_plan(book):
    """Who watches which group, station or pitch."""
    from app.models.trial import SPLITS, TrialAssignment, split_of
    from app.utils.trial_sheets import assessors_for
    ws = book.sheet('Assessor plan', 'Which group each assessor goes round with, or the station or pitch they stay at.')
    headers = ['Date', 'Assessor', 'For', 'Watches']
    book.heading(ws, headers)
    whole, number = {key: label for key, label, _ in SPLITS}, 1
    for day in _days(book):
        known = assessors_for(day.trial)
        for a in day.assignments:
            number += 1
            pitch = a.group - TrialAssignment.PITCH
            item = next((i for i in day.activities if i.id == a.activity_id), None)
            watches = ('Not watching' if a.group == TrialAssignment.NOBODY else item.pitch_name(pitch) if item and pitch > 0
                       else 'Stays here' if item and item.parent_id else day.group_name(a.group)
                       if a.group in day.groups else 'Everyone')
            for column, value in enumerate([book.data.name('trial_day', day.id), known.get(a.author_key, 'No longer here'),
                                            item.title if item else whole[split_of(a.group)], watches], start=1):
                _put(ws, number, column, value)
    for letter, width in zip('ABCD', (28, 22, 28, 24)):
        ws.column_dimensions[letter].width = width


# ── Everything else, pictures and the zip ──────────────────────────────────

def placed():
    """Every table with a place, so the_rest can find any without."""
    tables = {s[0] for _, _, _, sheets in BOOKS for s in sheets if isinstance(s, tuple)}
    return tables | {link for links in JOINED.values() for _, link, _, _ in links} | MADE | set(LEFT_OUT)


def the_rest(book):
    for name in sorted(set(book.data.conditions) - placed()):
        if book.data.rows(name):
            table_sheet(book, name, _title(name))


SHEETS = {f.__name__: f for f in (
    attendance_grid, reply_grid, schedule_grid, availability_grid, picks_grid, game_grid, player_totals, points_sheet,
    plays_sheet, trial_results, trial_scores, trial_groups, trial_timetable, trial_plan, the_rest)}


def make_book(data, key, made):
    """One workbook, as an openpyxl Workbook."""
    _, name, about, sheets = next(b for b in BOOKS if b[0] == key)
    book = Book(data, key, name, about)
    book.after = []  # sheets of totals, written once what they add up is there
    for sheet in sheets:
        if isinstance(sheet, tuple):
            table_sheet(book, *sheet)
        else:
            SHEETS[sheet](book)
    for fill in book.after:
        fill(book)
    book.finish(made)
    return book.wb


def _file_name(text):
    return re.sub(r'[^\w \-().]+', ' ', str(text or 'Untitled')).strip()[:80] or 'Untitled'


def _pictures(data):
    """(path, bytes) of every drawing, theory photo and photo of a trial
    sheet, read one at a time as they can be large."""
    used = set()

    def path(folder, name, mime):
        end = {'image/jpeg': 'jpg', 'image/webp': 'webp', 'application/pdf': 'pdf', 'image/svg+xml': 'svg'}.get(mime, 'png')
        base, n = f'pictures/{folder}/{_file_name(name)}', 1
        while (out := f'{base}{"" if n == 1 else f" {n}"}.{end}') in used:
            n += 1
        used.add(out)
        return out
    for table, column, mime, name in (
            ('drill_diagram', 'image_data', 'image_mime', lambda r: ('Plays', data.name('play', r['play_id'])) if r['play_id']
             else ('Drills', data.name('saved_drill', r['saved_drill_id']))),
            ('theory_image', 'data', 'mime_type', lambda r: ('Theory', f"Theory image {r['id']}")),
            ('trial_scan', 'data', 'mime_type', lambda r: ('Trial sheets', ' '.join(str(v) for v in (
                data.name('trial_activity', r['activity_id']) or data.name('trial_day', r['day_id']), r['author_name']) if v)))):
        source = data.tables[table]
        for row in data.rows(table):
            content = db.session.execute(select(source.c[column]).where(source.c.id == row['id'])).scalar()
            try:
                raw = base64.b64decode(content or '')
            except (binascii.Error, ValueError):
                continue
            if raw:
                yield path(*name(row), row[mime]), raw


README = """{team}: spreadsheets from Ultimate Coach
{made}

For carrying on if the site is down. Open them in Excel, Google Sheets
(upload the file to Drive, then open it) or Numbers. Each one starts with a
Read me sheet that says what's in it.

{books}
pictures/  drawings of plays and drills, theory photos, and photos of trial sheets

- Pick names and statuses from the dropdowns, so the totals can count them.
- Open them properly to see totals: a phone's quick preview leaves them blank.
- Changes you make here don't go back to the site. Keep a note of what to
  type in once it's working again.
- These hold people's contact details and private notes. Keep them somewhere
  only the people running the club can see, and delete old copies.
"""


def _made():
    return f"Made {datetime.utcnow():%d %B %Y, %H:%M} UTC. Anything added to the site since then isn't in here."


def one_spreadsheet(team, key):
    """(file name, open temporary file) of one workbook."""
    out = tempfile.TemporaryFile()
    make_book(Data(team.id), key, _made()).save(out)
    out.seek(0)
    return next(name for k, name, _, _ in BOOKS if k == key)[3:], out


def spreadsheets_zip(team):
    """An open temporary file with the zip in it."""
    made = _made()
    data, out = Data(team.id), tempfile.TemporaryFile()
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('READ ME FIRST.txt', README.format(team=team.name, made=made, books=''.join(
            f'{name}.xlsx\n    {about}\n' for _, name, about, _ in BOOKS)))
        for key, name, _, _ in BOOKS:
            with tempfile.TemporaryFile() as f:
                make_book(data, key, made).save(f)
                f.seek(0)
                z.writestr(f'{name}.xlsx', f.read())
        for path, raw in _pictures(data):
            z.writestr(path, raw, zipfile.ZIP_STORED)
    out.seek(0)
    return out
