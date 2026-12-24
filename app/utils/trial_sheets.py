"""Who watches whom at a trial, the paper sheets that come from it, and the
photos of those sheets once they're filled in."""
import base64
import io
from datetime import time

from PIL import Image, ImageOps

from app import db
from app.models.player import Player
from app.models.team_membership import TeamMembership
from app.models.trial import SPLIT_BASE, SPLITS, TrialAssignment, TrialScan, split_of
from app.models.user import User
from app.utils.trials import day_people

SPARE_ROWS = 2  # blank lines on a sheet, for anyone who turns up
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
    """{(author key, activity id): group} for single items, and
    {(author key, split): group} for the group they go round with."""
    return {(a.author_key, a.activity_id or split_of(a.group)): a.group for a in day.assignments}


def _whole(group):
    """0 for everyone (at a pitch, everyone who plays there), None for nobody,
    else the group."""
    return 0 if group in SPLIT_BASE.values() or group > TrialAssignment.PITCH else None if group == TrialAssignment.NOBODY else group


def group_for(assigned, key, activity):
    """The group an assessor watches for an item, 0 for everyone who comes to
    it, None if they aren't watching. Someone who stays at one station isn't
    at the others."""
    if (key, activity.id) in assigned:
        return _whole(assigned[(key, activity.id)])
    if activity.parent:
        if stays_at(assigned, key, activity.parent):
            return None
        if (key, activity.parent_id) in assigned:
            return _whole(assigned[(key, activity.parent_id)])
    return _whole(assigned.get((key, activity.split_used), TrialAssignment.NOBODY))


def stays_at(assigned, key, block):
    """The station of a block an assessor stays at, if they do."""
    return next((s for s in block.stations if (key, s.id) in assigned), None)


def pitch_for(assigned, key, activity):
    """The pitch an assessor stays at for a rotation of games, if they do."""
    group = assigned.get((key, activity.id), 0)
    return group - TrialAssignment.PITCH if group > TrialAssignment.PITCH else None


def goes_with(assigned, key):
    """The group they go round with: their mixed group, else their FMP / MMP
    one, else their team. None if they've no group."""
    found = [_whole(assigned[(key, split)]) for split, _, _ in SPLITS if (key, split) in assigned]
    return found[0] if found else None


def in_group(people, group):
    return [s for s in people if not group or group in s.numbers]


def set_assignments(day, keys, wanted):
    """Replace the assignments of the assessors in `keys` with
    `wanted`: [(key, activity id or None, group)]."""
    for row in list(day.assignments):
        if row.author_key in keys:
            day.assignments.remove(row)
    for key, activity_id, group in wanted:
        day.assignments.append(TrialAssignment(team_organization_id=day.team_organization_id, author_key=key,
                                               activity_id=activity_id, group=group))


def _sections(day, activity, group, people, starts):
    """A sheet's people under a heading for each group, in the order they
    come: [(heading or None, [signup])]. One group needs no heading."""
    split, found = activity.split_used, {}
    for s in people:
        found.setdefault(s.group_in(split), []).append(s)
    if group or set(found) <= {None}:
        return [(None, people)]
    out = []
    for g, members in found.items():
        at = starts.get((activity.id, g))
        words = [at.strftime('%H:%M') if at else '', day.group_name(g) if g else 'Not in a group']
        out.append(((g is None, at or time.min, g or 0), ' '.join(filter(None, words)), members))
    return [(heading, members) for _, heading, members in sorted(out, key=lambda row: row[0])]


def _row_height(sheet):
    """Millimetres for each name, so a sheet fills whole pages of A4 rather
    than running a line or two onto another."""
    look = sheet['activity'].look_for or ''
    rows = sum(len(members) for _, members in sheet['sections']) + SPARE_ROWS
    room = 217 - 7 * sum(1 for heading, _ in sheet['sections'] if heading) - (
        5 * (len(look) // 90 + look.count('\n') + 1) + 3 if look else 0)
    for pages in (1, 2, 3, 4):
        if (height := (room + 244 * (pages - 1)) / rows) >= 11.9:
            return round(min(height, 18), 1)
    return 11.9


def _game_sheets(day, item, rounds, people, assessors, assigned, only):
    """A sheet for each game, for whoever is watching it: the team they follow
    then the team it's playing, or both teams for someone who stays at the
    pitch. A game nobody is at has one with no name. Each assessor's are kept
    together, in time order."""
    found, blank = {}, []
    for number, (at, games, _) in enumerate(rounds, start=1):
        for pitch, a, b in games:
            watched = {}
            for key in assessors:
                group = group_for(assigned, key, item)
                if pitch_for(assigned, key, item) == pitch or (
                        group == 0 and pitch_for(assigned, key, item) is None):
                    watched[key] = None
                elif group in (a, b):
                    watched[key] = group
            for key, team in (watched or {None: None}).items():
                sides = [(t, in_group(people, t), team in (None, t)) for t in ((b, a) if team == b else (a, b))]
                game = {'at': at, 'round': number, 'pitch': item.pitch_name(pitch), 'team': team, 'sides': sides,
                        'groups': f'{sides[0][0]} {sides[1][0]}', **_game_heights(sides)}
                (found.setdefault(key, []) if key else blank).append(game)
    out = [{'activity': item, 'key': key, 'name': assessors[key], 'games': found[key]}
           for key in assessors if key in found]
    if blank:
        out.append({'activity': item, 'key': None, 'name': None, 'games': blank})
    return [sheet for sheet in out if only is None or sheet['key'] == only]


def _game_heights(sides):
    """Millimetres a row: two games to a page if they'll go, else one, with
    more room for the team being watched than for the one it's playing."""
    watched = sum(len(people) for _, people, watching in sides if watching)
    others = sum(len(people) for _, people, watching in sides if not watching)
    room = next((r for r in (82, 208) if r >= 10 * (watched + others)), 208)
    height = (room - 10 * others) / max(watched, 1)
    return {'height': round(max(10, min(height, 20)), 1), 'other_height': 10}


def drill_sheets(day, assessors, only=None):
    """The notes sheets, in running order: [{'activity', 'key', 'name',
    'group', 'at', 'columns': [(heading, unit)], 'sections', 'height'}].

    One for each item and assessor, with the people they watch. At a block of
    stations, whoever stays at one gets a sheet for it, and whoever goes round
    gets a single sheet with a column for each station in the order they reach
    it. Anyone nobody has been given goes on a sheet with the name left blank,
    so no trialist is missed. Games on pitches have 'games' in place of
    'sections' (see _game_sheets). `only`: just this assessor's."""
    people, assigned, starts, sheets = day_people(day), assignment_map(day), day.starts, []

    def add(activity, key, name, group, mine, columns=None):
        if only is None or key == only:
            sheet = {'activity': activity, 'key': key, 'name': name, 'group': group,
                     'at': starts.get((activity.id, group or None), starts.get((activity.id, None))),
                     'columns': columns, 'sections': _sections(day, activity, group, mine, starts)}
            sheets.append({**sheet, 'height': _row_height(sheet)})

    def everyone(item, watching, columns_for=lambda group: None):
        covered = set()
        for group, key, name in sorted(watching):
            mine = in_group(people, group)
            covered.update(s.id for s in mine)
            add(item, key, name, group, mine, columns_for(group))
        left = [s for s in people if s.id not in covered]
        for group in sorted({s.group_in(item.split) or 0 for s in left}):
            add(item, None, None, group or None, [s for s in left if (s.group_in(item.split) or 0) == group],
                columns_for(group))

    for item in day.items:
        if item.has_games and (rounds := day.rounds_of(item)):
            sheets += _game_sheets(day, item, rounds, people, assessors, assigned, only)
            continue
        if not item.is_block:
            if item.watched:
                everyone(item, [(group, key, name) for key, name in assessors.items()
                                if (group := group_for(assigned, key, item)) is not None])
            continue
        staying = {key: station for key in assessors if (station := stays_at(assigned, key, item))}
        for station in item.stations:
            for key in (k for k, s in staying.items() if s is station):
                add(station, key, assessors[key], 0, people)

        def in_turn(group):
            stops = [(starts.get((s.id, group)), n, s) for n, s in enumerate(item.stations)]
            stops.sort(key=lambda stop: (stop[0] or time.min, stop[1]))
            return [(f"{at.strftime('%H:%M')} {s.title}" if at else s.title, s.result_unit) for at, _, s in stops]
        going = [(group, key, name) for key, name in assessors.items() if key not in staying and item.stations
                 and (group := group_for(assigned, key, item.stations[0])) is not None]
        if set(staying.values()) >= set(item.stations):  # every station has someone, so nobody can be missed
            for group, key, name in sorted(going):
                add(item, key, name, group, in_group(people, group), in_turn(group))
        elif item.stations:
            everyone(item, going, in_turn)
    return sheets


def score_sheets(day, assessors, only=None):
    """One scoring sheet for each assigned assessor: the group they go round
    with. If nobody has one, everyone each of them sees in their drills; if
    nobody is assigned at all, one with no name, for everyone."""
    people, assigned, sheets = day_people(day), assignment_map(day), []
    leads = any(goes_with(assigned, key) is not None for key in assessors)
    for key, name in assessors.items():
        own = goes_with(assigned, key)
        if own is None and leads and key != only:  # at one drill all day: their notes are on its sheet
            continue
        groups = {own} if own is not None else {group_for(assigned, key, a) for a in day.watched} - {None}
        if groups and only in (None, key):
            sheets.append({'key': key, 'name': name, 'people': people if 0 in groups else
                           [s for s in people if groups & set(s.numbers)]})
    if not sheets:
        sheets.append({'key': only, 'name': assessors.get(only), 'people': people})
    return sheets


def who_on(day, assessors):
    """Who's assessing, for the schedule: {activity id: [(group, [names])]}.
    A station has whoever stays there; its block has whoever goes round. For
    a pitch it's {(activity id, pitch): [names]}."""
    assigned, out = assignment_map(day), {}
    for item in day.items:
        if item.is_block and item.stations:
            going = {}
            for key, name in assessors.items():
                station = stays_at(assigned, key, item)
                if station:
                    out.setdefault(station.id, []).append((0, [name]))
                elif (group := group_for(assigned, key, item.stations[0])) is not None:
                    going.setdefault(group, []).append(name)
            out[item.id] = sorted(going.items())
        elif item.watched:
            groups = {}
            for key, name in assessors.items():
                group = group_for(assigned, key, item)
                if item.has_games and (pitch := pitch_for(assigned, key, item)):
                    out.setdefault((item.id, pitch), []).append(name)
                elif group is not None:
                    groups.setdefault(group, []).append(name)
            out[item.id] = sorted(groups.items())
    return out


# ── Scans ──────────────────────────────────────────────────────────────────

class BadScan(ValueError):
    """A file we can't keep, in words for whoever sent it."""


def save_scan(file, day, uploaded_by, activity=None, author_key=None, author_name=None, group=None,
              other_group=None):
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
                     author_key=author_key, author_name=author_name, group=group,
                     other_group=other_group, uploaded_by=uploaded_by, mime_type=mime, data=base64.b64encode(raw).decode('ascii'))
    db.session.add(scan)
    return scan


def qr_code(url):
    from app.utils.playbook_export import _qr_data_uri
    return _qr_data_uri(url)
