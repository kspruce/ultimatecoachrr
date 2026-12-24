"""Trialists pasted from a spreadsheet, such as the club's form responses.

With a heading row, columns are recognised by their heading and the form's
other answers are kept with the person's experience, for the leaders. Columns
we don't recognise (last year's scores, assessors' names) are left out.
Without headings it's name, email, phone.
"""
import csv
import io
import re

from app.utils.trials import clean_email, one_line

MAX_PEOPLE = 500
_PHONE = re.compile(r'\+?[\d ()-]{6,}')
# (field, a pattern its heading contains), first match wins
_COLUMNS = [
    ('shirt', r'(shirt|jersey|kit|squad|playing|bib)\b.*(number|\bno\b|#)|^bib$'),
    ('emergency_contact', r'emergency'), ('matchup', r'match'), ('email', r'e-?mail'), ('phone', r'phone|mobile'),
    ('needs', r'injur|medical|access need'),
    ('preferred', r'preferred name|nickname'), ('position', r'\bposition'),
    ('extra', r'pronoun|years|career|strength|what line|preferred line|plans|interest|available|able attend'
              r'|able to attend|commitment|other teams|questions|experience|aged? 18|filmed|played'),
    ('name', r'\bname\b'),
]


def _field(heading):
    return next((field for field, pattern in _COLUMNS if re.search(pattern, heading.lower())), None)


def _matchup(text):
    text = text.lower()
    return 'female' if re.search(r'female|woman|women|fmp', text) else 'male' if re.search(r'male|\bm[ae]n|mmp', text) \
        else None


def _position(text):
    text = text.lower()
    return next((key for key in ('handler', 'cutter') if text.startswith(key)),
                'both' if text.startswith(('hybrid', 'both')) else None)


def _shirt(text):
    found = re.fullmatch(r'#?\s*(\d{1,3})(\.0)?', (text or '').strip())
    return int(found[1]) if found else None


def _by_heading(headings, cells):
    fields = [_field(h) for h in headings]
    person, extra = {}, []
    for heading, field, cell in zip(headings, fields, cells):
        cell = cell.strip()
        if not cell or cell.startswith('#') or field is None:  # '#ERROR!' from a sheet
            continue
        if field == 'extra':
            extra.append(f'{one_line(heading, 80)}: {cell}')
        elif field not in person:
            person[field] = cell
    name = one_line(person.get('name'), 100)
    preferred = one_line(person.get('preferred'), 30)
    if name and preferred and preferred.lower() not in name.lower():
        name = f'{name} ({preferred})'[:100]
    return {'name': name, 'email': clean_email(person.get('email')), 'bad_email': bool(person.get('email')),
            'phone': one_line(person.get('phone'), 40) or None, 'matchup': _matchup(person.get('matchup', '')),
            'position': _position(person.get('position', '')), 'needs': person.get('needs', '')[:3000] or None,
            'emergency_contact': one_line(person.get('emergency_contact'), 200) or None,
            'shirt': _shirt(person.get('shirt')), 'experience': '\n'.join(extra)[:3000] or None}


def _is_headings(row):
    fields = [_field(c) if len(c) < 200 else None for c in row]
    return ('name' in fields and not any(clean_email(c) for c in row)
            and ('email' in fields or row[0].strip().lower() in ('name', 'full name')))


def _plain(cells):
    email = next((clean_email(c) for c in cells if clean_email(c)), None)
    phone = next((c for c in cells[1:] if _PHONE.fullmatch(c)), None)
    return {'name': '' if clean_email(cells[0]) else cells[0][:100], 'email': email,
            'bad_email': len(cells) > 1 and bool(cells[1]), 'phone': phone[:40] if phone else None}


def read_people(text):
    """([{'name', 'email', ...}], [start of each line we couldn't use])."""
    tabs = '\t' in text
    # Sheets puts quotes round a cell with line breaks in it; csv puts it back together
    rows = list(csv.reader(io.StringIO(text), delimiter='\t' if tabs else ',', skipinitialspace=not tabs))
    rows = [row for row in rows if any(c.strip() for c in row)]
    # The headings may sit under a row or two of titles
    at = next((n for n, row in enumerate(rows[:5]) if _is_headings(row)), None)
    headings = rows[at] if at is not None else None
    people, skipped = [], []
    for row in rows[at + 1 if headings else 0:]:
        person = _by_heading(headings, row) if headings else _plain([one_line(c, 200) for c in row])
        if not person['name'] or (person.pop('bad_email') and not person['email']):
            skipped.append(' '.join(c for c in row if c.strip())[:60])
            continue
        person.pop('bad_email', None)
        people.append(person)
        if len(people) >= MAX_PEOPLE:
            break
    return people, skipped
