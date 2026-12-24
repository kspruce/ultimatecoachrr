"""Trials: scoring, groups and the review table. See app/models/trial.py."""
import random
import re

from sqlalchemy.exc import IntegrityError

from app import db
from app.models.team_settings import TeamSettings
from app.models.trial import (
    FMP_BASE, MAX_MINIS, MMP_BASE, SPLIT_BASE, TrialAssignment, TrialDrillNote, TrialNote, TrialResult, TrialScore,
)

STARTER_CRITERIA = [
    ('Throwing', 'Range, breaks, and throws under pressure'),
    ('Cutting', 'Timing, separation, clearing out'),
    ('Defence', 'Positioning, effort, winning the matchup'),
    ('Decision making', 'Disc choices, field awareness'),
    ('Athleticism', 'Speed, change of direction, engine'),
    ('Attitude', 'Coachable, communicates, good spirit'),
]
MAX_NOTE = 4000
_EMAIL = re.compile(r'[^@\s,;<>"]+@[^@\s,;<>"]+\.[^@\s,;<>"]+')


def trials_on(team_id):
    """Is the Trials feature on for the team? (On unless switched off.)"""
    if not team_id:
        return False
    settings = TeamSettings.query.filter_by(team_id=team_id).first()
    return settings is None or bool(settings.trials_enabled)


def one_line(text, limit):
    return ' '.join((text or '').split())[:limit]


def clean_email(text):
    """The address, lower-cased, or None if it isn't one."""
    text = (text or '').strip().lower()
    return text if len(text) <= 120 and _EMAIL.fullmatch(text) else None


# ── On the day ─────────────────────────────────────────────────────────────

def day_people(day):
    """The day's signups: checked in first, then by shirt number and name. People who
    said they can't come are left out."""
    rows = [s for s in day.signups if s.attended or s.status == 'going']
    return sorted(rows, key=lambda s: (not s.attended, s.trialist.shirt is None, s.trialist.shirt or 0,
                                       s.trialist.name.lower()))


def shared_shirts(signups):
    """[(number, [names])] for shirt numbers more than one person is wearing."""
    found = {}
    for s in signups:
        if s.trialist.shirt is not None:
            found.setdefault(s.trialist.shirt, []).append(s.trialist.name)
    return [(number, sorted(names)) for number, names in sorted(found.items()) if len(names) > 1]


def _deal(day, split, people, numbers):
    """Deal people round the groups, spreading match-ups and positions."""
    random.shuffle(people)
    people.sort(key=lambda s: (s.trialist.matchup or '', s.trialist.position or ''))
    for i, signup in enumerate(people):
        signup.put_in(split, numbers[i % len(numbers)])


def split_groups(day, split, count, mmp_count=0):
    """Make even groups of whoever is checked in, or everyone coming if nobody
    is yet. For 'matchup', `count` FMP groups and `mmp_count` MMP ones; anyone
    who hasn't said who they match up with is left to be placed by hand."""
    people = [s for s in day.signups if s.attended] or day.coming
    for signup in day.signups:
        signup.put_in(split, None)
    set_count(day, split, count, mmp_count)
    if split == 'matchup':
        for key, base, n in (('female', FMP_BASE, count), ('male', MMP_BASE, mmp_count)):
            if n:
                _deal(day, split, [s for s in people if s.trialist.matchup == key], range(base + 1, base + n + 1))
    else:
        _deal(day, split, people, range(SPLIT_BASE[split] + 1, SPLIT_BASE[split] + count + 1))
    drop_lost_groups(day)


def set_count(day, split, count, mmp_count=0):
    if split == 'matchup':
        day.fmp_groups, day.mmp_groups = count, mmp_count
    elif split == 'teams':
        day.team_count = count
    elif split == 'minis':
        day.mini_count = count
    else:
        day.group_count = count


def deal_minis(day, size, apart):
    """Mini teams of about `size` (any left over join a team, so some have one
    more). `apart`: FMPs and MMPs in teams of their own."""
    people = [s for s in day.signups if s.attended] or day.coming
    for signup in day.signups:
        signup.mini_team = None
    names = {n: name for n, name in (day.group_names or {}).items() if int(n) < SPLIT_BASE['minis']}
    lots = [('', people)] if not apart else [
        (word, [s for s in people if s.trialist.matchup == key]) for key, word in (('female', 'FMP'), ('male', 'MMP'))]
    last = SPLIT_BASE['minis']
    for word, lot in lots:
        count = min(max(1, len(lot) // size), MAX_MINIS // len(lots)) if lot else 0
        numbers = range(last + 1, last + count + 1)
        if count:
            _deal(day, 'minis', lot, numbers)
        if word:
            names.update({str(n): f'{word} mini {i}' for i, n in enumerate(numbers, start=1)})
        last += count
    day.mini_count = last - SPLIT_BASE['minis']
    day.group_names = names or None
    drop_lost_groups(day)


def combine_into_teams(day, split, teams):
    """Scrim teams made of whole groups: {group number: team 1, 2...}."""
    for signup in day.signups:
        team = teams.get(signup.group_in(split))
        signup.team = SPLIT_BASE['teams'] + team if team else None
    day.team_count = max(teams.values(), default=0)
    drop_lost_groups(day)


def drop_lost_groups(day):
    """Nobody can watch a group, or a pitch, that's gone."""
    keep = {*day.groups, *SPLIT_BASE.values(), TrialAssignment.NOBODY}
    pitches = {a.id: a.pitches for a in day.activities if a.has_games}
    for row in list(day.assignments):
        pitch = row.group - TrialAssignment.PITCH
        if pitch > pitches.get(row.activity_id, 0) if pitch > 0 else row.group not in keep:
            day.assignments.remove(row)


# ── Scoring ────────────────────────────────────────────────────────────────

def my_sheet(day, author_key):
    """What this assessor has already written: ({(trialist, criterion): score}, {trialist: note})."""
    scores = TrialScore.query.filter_by(day_id=day.id, author_key=author_key).all()
    notes = TrialNote.query.filter_by(day_id=day.id, author_key=author_key).all()
    return {(s.trialist_id, s.criterion_id): s.score for s in scores}, {n.trialist_id: n for n in notes}


class BadSave(ValueError):
    """Something that can't be saved, in words for the assessor."""


def save_mark(day, author_key, author_name, data):
    """Save one thing an assessor changed: {'trialist', 'field', 'id',
    'value'}. Each is set to its latest value, so sending it twice (a phone
    catching up after losing signal) is harmless."""
    for attempt in (1, 2):
        try:
            _apply_mark(day, author_key, author_name, data)
            db.session.commit()
            return
        except IntegrityError:  # the same save landed twice at once: the row exists now
            db.session.rollback()
            if attempt == 2:
                raise


def _apply_mark(day, author_key, author_name, data):
    trialist_id = data.get('trialist')
    signup = next((s for s in day.signups if s.trialist_id == trialist_id), None)
    if signup is None:
        raise BadSave("That person isn't at this trial.")
    field, value = data.get('field'), data.get('value')
    stamp = {'team_organization_id': day.team_organization_id, 'trialist_id': trialist_id}
    if field == 'score':
        criterion = next((c for c in day.trial.criteria if c.id == data.get('id')), None)
        if criterion is None:
            raise BadSave('That score is no longer being used. Refresh the page.')
        key = {'trialist_id': trialist_id, 'day_id': day.id, 'criterion_id': criterion.id, 'author_key': author_key}
        row = TrialScore.query.filter_by(**key).first()
        if value is None:
            if row:
                db.session.delete(row)
            return
        if value not in (1, 2, 3, 4, 5) or isinstance(value, bool):
            raise BadSave('Scores go from 1 to 5.')
        if row is None:
            row = TrialScore(team_organization_id=day.team_organization_id, **key)
            db.session.add(row)
        row.score, row.author_name = int(value), author_name
    elif field in ('note', 'standout', 'verdict'):
        key = {'trialist_id': trialist_id, 'day_id': day.id, 'author_key': author_key}
        row = TrialNote.query.filter_by(**key).first()
        if row is None:
            row = TrialNote(team_organization_id=day.team_organization_id, standout=False, **key)
            db.session.add(row)
        row.author_name = author_name
        if field == 'note':
            row.body = str(value or '').strip()[:MAX_NOTE] or None
        elif field == 'verdict':
            if value not in (None, *TrialNote.VERDICT_LABELS):
                raise BadSave('Choose yes, maybe or no.')
            row.verdict = value
        else:
            row.standout = bool(value)
        if not row.body and not row.standout and not row.verdict:
            if row in db.session.new:
                db.session.expunge(row)
            else:
                db.session.delete(row)
    elif field == 'drill_note':
        activity = next((a for a in day.activities if a.id == data.get('id')), None)
        if activity is None:
            raise BadSave('That drill is no longer on the run sheet. Refresh the page.')
        row = TrialDrillNote.query.filter_by(trialist_id=trialist_id, activity_id=activity.id,
                                             author_key=author_key).first()
        body = str(value or '').strip()[:MAX_NOTE]
        if not body:
            if row:
                db.session.delete(row)
            return
        if row is None:
            row = TrialDrillNote(activity_id=activity.id, author_key=author_key, **stamp)
            db.session.add(row)
        row.body, row.author_name = body, author_name
    elif field == 'result':
        activity = next((a for a in day.activities if a.id == data.get('id') and a.result_unit), None)
        if activity is None:
            raise BadSave('That test is no longer on the run sheet. Refresh the page.')
        row = TrialResult.query.filter_by(trialist_id=trialist_id, activity_id=activity.id).first()
        if value in (None, ''):
            if row:
                db.session.delete(row)
            return
        try:
            number = float(str(value).replace(',', '.'))
        except ValueError:
            number = None
        if number is None or not 0 <= number < 1e6:  # also turns away nan
            raise BadSave('Results are a number, like 1.92 or 14.')
        if row is None:
            row = TrialResult(activity_id=activity.id, **stamp)
            db.session.add(row)
        row.value, row.author_name = number, author_name
    else:
        raise BadSave('Nothing to save.')


# ── Review ─────────────────────────────────────────────────────────────────

def _mean(values):
    values = [v for v in values if v is not None]
    return sum(values) / len(values) if values else None


def summarise(trialist, criteria, day_id=None):
    """One trialist's row: the average for each criterion over every assessor
    (and day), and the overall, the average of those averages, so someone
    scored on one thing by six people isn't skewed towards it."""
    scores = [s for s in trialist.scores if day_id in (None, s.day_id)]
    notes = [n for n in trialist.notes if day_id in (None, n.day_id)]
    drill_notes = [n for n in trialist.drill_notes if day_id in (None, n.activity.day_id)]
    averages = {c.id: _mean([s.score for s in scores if s.criterion_id == c.id]) for c in criteria}
    signups = [s for s in trialist.signups if day_id in (None, s.day_id)]
    return {
        'trialist': trialist,
        'averages': averages,
        'overall': _mean(averages.values()),
        'assessors': len({s.author_key for s in scores + notes + drill_notes}),
        'standouts': sum(1 for n in notes if n.standout),
        'notes': sum(1 for n in notes if n.body) + len(drill_notes),
        'verdicts': [(key, count) for key in ('yes', 'maybe', 'no')
                     if (count := sum(1 for n in notes if n.verdict == key))],
        'attended': sum(1 for s in signups if s.attended),
        'results': {r.activity_id: r.value for r in trialist.results},
    }


def review_rows(trial, day_id=None, matchup='', outcome='', sort='overall'):
    """The review table: best first; people with nothing to compare go last."""
    rows = []
    for trialist in trial.trialists:
        if matchup and trialist.matchup != matchup:
            continue
        if outcome and (trialist.outcome or 'none') != outcome:
            continue
        row = summarise(trialist, trial.criteria, day_id)
        if day_id and not (row['attended'] or row['assessors']):
            continue
        rows.append(row)
    rows.sort(key=lambda r: r['trialist'].name.lower())
    if sort == 'name':
        return rows
    lower_first = False
    if sort == 'verdict':  # net yeses; a maybe counts for nothing either way
        def value(r):
            votes = dict(r['verdicts'])
            return votes.get('yes', 0) - votes.get('no', 0) if votes else None
    elif sort == 'tier':
        lower_first = True
        value = lambda r: r['trialist'].tier  # noqa: E731
    elif sort.startswith('c') and sort[1:].isdigit():
        value = lambda r: r['averages'].get(int(sort[1:]))  # noqa: E731
    elif sort.startswith('t') and sort[1:].isdigit():
        test = next((a for a in tests(trial) if a.id == int(sort[1:])), None)
        lower_first = bool(test and test.lower_is_better)
        value = lambda r: r['results'].get(int(sort[1:]))  # noqa: E731
    else:
        value = lambda r: r['overall']  # noqa: E731
    rows.sort(key=lambda r: (value(r) is None, (value(r) or 0) * (1 if lower_first else -1)))
    return rows


def tests(trial, day_id=None):
    """Run-sheet items with a result to write down, in order."""
    return [a for d in trial.days if day_id in (None, d.id) for a in d.in_order if a.result_unit]


def note_columns(trial, day_id=None):
    """A column for each assessor on each date who has written anything:
    [(day, author key, name)]."""
    found = {}
    for trialist in trial.trialists:
        rows = ([(n.day_id, n) for n in trialist.notes] + [(n.activity.day_id, n) for n in trialist.drill_notes])
        for d, note in rows:
            found[(d, note.author_key)] = note.author_name
    return [(day, key, name) for day in trial.days if day_id in (None, day.id)
            for (d, key), name in sorted(found.items(), key=lambda kv: kv[1].lower()) if d == day.id]


def notes_by(trialist, day, author_key):
    """What one assessor wrote about someone on one date: {'note': their
    overall TrialNote or None, 'drills': [(title, text)] in running order}."""
    order = {a.id: (n, a.title) for n, a in enumerate(day.in_order)}
    drills = sorted((order[n.activity_id], n.body) for n in trialist.drill_notes
                    if n.author_key == author_key and n.activity_id in order)
    return {'note': next((n for n in trialist.notes if n.day_id == day.id and n.author_key == author_key), None),
            'drills': [(title, body) for (_, title), body in drills]}


def notes_text(entry):
    """`notes_by` as one spreadsheet cell."""
    note, parts = entry['note'], []
    if note and note.verdict:
        parts.append(note.VERDICT_LABELS[note.verdict].upper())
    if note and note.standout:
        parts.append('Standout')
    if note and note.body:
        parts.append(note.body)
    return '\n'.join(parts + [f'{title}: {body}' for title, body in entry['drills']])


def csv_cell(value):
    """Text that a spreadsheet won't run as a formula (trialists type some of it)."""
    if value is None:
        return ''
    text = str(value)
    if isinstance(value, str) and text[:1] in ('=', '+', '-', '@', '\t', '\r'):
        return "'" + text
    return text
