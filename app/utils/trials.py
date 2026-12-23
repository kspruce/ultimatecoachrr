"""Trials: scoring, groups, bibs and the review table. See app/models/trial.py."""
import random
import re

from sqlalchemy.exc import IntegrityError

from app import db
from app.models.team_settings import TeamSettings
from app.models.trial import TrialNote, TrialResult, TrialScore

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
    """The day's signups: checked in first, then by bib and name. People who
    said they can't come are left out."""
    rows = [s for s in day.signups if s.attended or s.status == 'going']
    return sorted(rows, key=lambda s: (not s.attended, s.trialist.bib is None, s.trialist.bib or 0,
                                       s.trialist.name.lower()))


def give_bibs(trial, signups):
    """Number everyone who hasn't a bib yet; a bib is theirs for every day."""
    used = {t.bib for t in trial.trialists if t.bib}
    number = 1
    for signup in sorted(signups, key=lambda s: s.trialist.name.lower()):
        if signup.trialist.bib:
            continue
        while number in used:
            number += 1
        signup.trialist.bib = number
        used.add(number)


def split_groups(day, count):
    """Deal the people at the day into `count` even groups, spreading
    match-ups and positions across them. Uses whoever is checked in, or
    everyone coming if nobody is yet."""
    people = [s for s in day.signups if s.attended] or day.coming
    for signup in day.signups:
        signup.group = None
    random.shuffle(people)
    people.sort(key=lambda s: (s.trialist.matchup or '', s.trialist.position or ''))
    for i, signup in enumerate(people):
        signup.group = i % count + 1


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
    elif field in ('note', 'standout'):
        key = {'trialist_id': trialist_id, 'day_id': day.id, 'author_key': author_key}
        row = TrialNote.query.filter_by(**key).first()
        if row is None:
            row = TrialNote(team_organization_id=day.team_organization_id, standout=False, **key)
            db.session.add(row)
        row.author_name = author_name
        if field == 'note':
            row.body = str(value or '').strip()[:MAX_NOTE] or None
        else:
            row.standout = bool(value)
        if not row.body and not row.standout:
            if row in db.session.new:
                db.session.expunge(row)
            else:
                db.session.delete(row)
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
    averages = {c.id: _mean([s.score for s in scores if s.criterion_id == c.id]) for c in criteria}
    signups = [s for s in trialist.signups if day_id in (None, s.day_id)]
    return {
        'trialist': trialist,
        'averages': averages,
        'overall': _mean(averages.values()),
        'assessors': len({s.author_key for s in scores}),
        'standouts': sum(1 for n in notes if n.standout),
        'notes': sum(1 for n in notes if n.body),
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
    if sort.startswith('c') and sort[1:].isdigit():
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
    return [a for d in trial.days if day_id in (None, d.id) for a in d.activities if a.result_unit]


def csv_cell(value):
    """Text that a spreadsheet won't run as a formula (trialists type some of it)."""
    if value is None:
        return ''
    text = str(value)
    if isinstance(value, str) and text[:1] in ('=', '+', '-', '@', '\t', '\r'):
        return "'" + text
    return text
