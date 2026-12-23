"""Who watches whom at a trial, the paper sheets that come from it, and the
photos of those sheets once they're filled in."""
import base64
import io

from PIL import Image, ImageOps

from app import db
from app.models.player import Player
from app.models.team_membership import TeamMembership
from app.models.trial import TrialAssignment, TrialScan
from app.models.user import User
from app.utils.trials import day_people

LEADER_ROLES = ('coach', 'captain', 'admin')
SCAN_SIZE, MAX_PDF, MAX_SCANS = 2200, 8 * 1024 * 1024, 300


def leader_name(user, team_id):
    player = Player.query.filter_by(user_id=user.id, team_organization_id=team_id).first()
    return (player.name if player else user.username)[:100]


def assessors_for(trial):
    """{author key: name} of everyone who can be given people to watch: guest
    assessors with access, then the club's coaches, captains and admins."""
    found = {f'a{a.id}': a.name for a in trial.assessors if a.active}
    leaders = (User.query.join(TeamMembership, TeamMembership.user_id == User.id)
               .filter(TeamMembership.team_organization_id == trial.team_organization_id,
                       TeamMembership.role.in_(LEADER_ROLES)).all())
    names = {f'u{u.id}': leader_name(u, trial.team_organization_id) for u in leaders}
    found.update(sorted(names.items(), key=lambda kv: kv[1].lower()))
    return found


def assignment_map(day):
    """{(author key, activity id or None): group number, 0 for everyone}"""
    return {(a.author_key, a.activity_id): a.group for a in day.assignments}


def group_for(assigned, key, activity_id=None):
    """The group an assessor watches for an item: its own row, else their
    all-day one. None if they aren't watching it."""
    group = assigned.get((key, activity_id), assigned.get((key, None)))
    return None if group == TrialAssignment.NOBODY else group


def in_group(people, group):
    return [s for s in people if not group or s.group == group]


def set_assignments(day, keys, wanted):
    """Replace the assignments of the assessors in `keys` with
    `wanted`: {(key, activity id or None): group}."""
    for row in list(day.assignments):
        if row.author_key in keys:
            day.assignments.remove(row)
    for (key, activity_id), group in wanted.items():
        day.assignments.append(TrialAssignment(team_organization_id=day.team_organization_id, author_key=key,
                                               activity_id=activity_id, group=group))


def drill_sheets(day, assessors, only=None):
    """A sheet for each item and the assessor watching it, with their people:
    [{'activity', 'key', 'name', 'group', 'people'}]. Anyone nobody has been
    given goes on a sheet with the name left blank, so no trialist is missed.
    `only`: just this assessor's."""
    people, assigned, sheets = day_people(day), assignment_map(day), []
    for activity in day.watched:
        rows, covered = [], set()
        for key, name in assessors.items():
            group = group_for(assigned, key, activity.id)
            if group is None:
                continue
            mine = in_group(people, group)
            covered.update(s.id for s in mine)
            rows.append({'activity': activity, 'key': key, 'name': name, 'group': group, 'people': mine})
        left = [s for s in people if s.id not in covered]
        for group in sorted({s.group or 0 for s in left}):
            rows.append({'activity': activity, 'key': None, 'name': None, 'group': group or None,
                         'people': [s for s in left if (s.group or 0) == group]})
        rows.sort(key=lambda r: (r['group'] or 0, r['key'] is None))
        sheets += [r for r in rows if only is None or r['key'] == only]
    return sheets


def score_sheets(day, assessors, only=None):
    """One scoring sheet for each assigned assessor: their all-day group, or
    everyone they see if they only have single drills. One with no name, for
    everyone, if nobody is assigned."""
    people, assigned, sheets = day_people(day), assignment_map(day), []
    for key, name in assessors.items():
        all_day = group_for(assigned, key)
        groups = {all_day} if all_day is not None else {group_for(assigned, key, a.id) for a in day.watched} - {None}
        if groups and only in (None, key):
            sheets.append({'key': key, 'name': name, 'people': people if 0 in groups else
                           [s for s in people if s.group in groups]})
    if not sheets:
        sheets.append({'key': only, 'name': assessors.get(only), 'people': people})
    return sheets


def who_on(day, assessors):
    """{activity id: [(group, [names])]} for the schedule."""
    assigned, out = assignment_map(day), {}
    for activity in day.activities:
        groups = {}
        for key, name in assessors.items():
            group = group_for(assigned, key, activity.id)
            if group is not None and activity.watched:
                groups.setdefault(group, []).append(name)
        out[activity.id] = sorted(groups.items())
    return out


# ── Scans ──────────────────────────────────────────────────────────────────

class BadScan(ValueError):
    """A file we can't keep, in words for whoever sent it."""


def save_scan(file, day, uploaded_by, activity=None, author_key=None, author_name=None, group=None):
    """Keep a photo (turned upright, shrunk, location data dropped) or a PDF."""
    raw = file.read(MAX_PDF + 1)
    if len(raw) > MAX_PDF:
        raise BadScan(f'{file.filename} is too big. The limit is 8 MB.')
    if raw.startswith(b'%PDF-'):
        mime = 'application/pdf'
    else:
        try:
            image = ImageOps.exif_transpose(Image.open(io.BytesIO(raw), formats=('JPEG', 'PNG', 'WEBP')))
            image = image.convert('RGB')
        except Exception:  # Pillow raises all sorts for broken or enormous files
            raise BadScan(f"{file.filename or 'That file'} isn't a photo or PDF we can read. Use JPEG, PNG or PDF.")
        image.thumbnail((SCAN_SIZE, SCAN_SIZE))
        out = io.BytesIO()
        image.save(out, 'JPEG', quality=78, optimize=True)
        raw, mime = out.getvalue(), 'image/jpeg'
    scan = TrialScan(team_organization_id=day.team_organization_id, day=day, activity=activity,
                     author_key=author_key, author_name=author_name, group=group, uploaded_by=uploaded_by,
                     mime_type=mime, data=base64.b64encode(raw).decode('ascii'))
    db.session.add(scan)
    return scan


def qr_code(url):
    from app.utils.playbook_export import _qr_data_uri
    return _qr_data_uri(url)
