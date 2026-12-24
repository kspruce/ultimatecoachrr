"""Club trials: plan the days, run them, and review who did what.

Kept apart from the roster on purpose. A trialist is a Trialist row, never a
Player: nothing here adds anyone to the roster, a season or a squad, and the
trial days aren't training sessions. The only link out is a run-sheet item
that may point at a drill in the club's library.

- Trial: one set of trials ("Trials 2027"): what the public page says, what's
  being assessed, and whether the results are out.
- TrialDay: one date. Open to anyone who registers, or invite only.
- TrialActivity: a line of the day's run sheet. May use a drill, and may be a
  test with a result to write down (a time, a count). One of kind 'stations'
  is a block of drills run at once: its `stations` are TrialActivity rows too,
  and the groups go round them, a turn at each. A game with `pitches` is a
  rotation of the teams across them (app/utils/trial_games.py).
- TrialCriterion: something every trialist is scored on, 1 to 5.
- Trialist: someone trialling. No account: their access code opens their page.
- TrialSignup: a trialist on a day (invited / coming / not coming), whether
  they turned up, and their groups on the day.
- TrialAssessor: a guest assessor from outside the club, with an access code.
- TrialAssignment: which group an assessor watches, for the whole day or for
  one item on the run sheet (groups rotate, assessors often don't).
- TrialScan: a photo or PDF of a sheet filled in on paper.
- TrialScore / TrialNote / TrialDrillNote / TrialResult: what was seen. A
  TrialNote is about the day as a whole and carries the assessor's verdict
  (yes / maybe / no); a TrialDrillNote is about one item. Scores and notes are
  one per assessor, so saving again changes your own; a test result is one
  per trialist, whoever wrote it down.

The people at a day are split three ways, and each item on the run sheet says
which it uses: mixed groups, FMP and MMP groups, scrim teams, or mini teams
for 3v3 (SPLITS).
Group numbers never overlap between them, so one number says which group is
meant: 1, 2... are mixed groups, 101... FMP, 151... MMP, 201... scrim teams
and 301... mini teams.

`author_key` says who scored: 'u<user id>' for a login, 'a<assessor id>' for
a guest assessor.
"""
import secrets
from datetime import datetime, timedelta

from app import db

# No 0/O, 1/I/L or U, so a code can be read out across a pitch
CODE_ALPHABET = '23456789ABCDEFGHJKMNPQRSTVWXYZ'
CODE_LENGTH = 8


# (key, what it's called, the TrialSignup attribute holding it)
SPLITS = [('groups', 'Mixed groups', 'group'), ('matchup', 'FMP and MMP groups', 'match_group'),
          ('teams', 'Scrim teams', 'team'), ('minis', 'Mini teams', 'mini_team')]
SPLIT_BASE = {'groups': 0, 'matchup': 100, 'teams': 200, 'minis': 300}  # the base itself means everyone in the split
FMP_BASE, MMP_BASE = 100, 150
MAX_GROUPS, MAX_MINIS = 20, 60


def split_of(number):
    return 'minis' if number >= 300 else 'teams' if number >= 200 else 'matchup' if number >= 100 else 'groups'


def clean_code(text):
    """A typed code as it's stored: 'abcd-2345' -> 'ABCD2345'."""
    return ''.join(c for c in (text or '').upper() if c.isalnum())[:20]


def new_code():
    """A random access code (29^8 of them; the column is unique too)."""
    return ''.join(secrets.choice(CODE_ALPHABET) for _ in range(CODE_LENGTH))


def show_code(code):
    return f'{code[:4]}-{code[4:]}'


class Trial(db.Model):
    __tablename__ = 'trial'
    STATUSES = [('draft', 'Draft'), ('open', 'Registration open'), ('closed', 'Registration closed'),
                ('finished', 'Finished')]
    STATUS_LABELS = dict(STATUSES)

    id = db.Column(db.Integer, primary_key=True)
    team_organization_id = db.Column(db.Integer, db.ForeignKey('team_organization.id'), nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text)                 # public
    contact_email = db.Column(db.String(120))        # public
    teams = db.Column(db.String(200))                # what you can be offered a place on: "Herd 1, Herd 2"
    status = db.Column(db.String(10), nullable=False, default='draft', server_default='draft')
    public_token = db.Column(db.String(32), nullable=False, unique=True, default=lambda: secrets.token_urlsafe(9))
    # Trialists see their own decision and feedback once this is set
    results_released_at = db.Column(db.DateTime)
    created_by_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='SET NULL'))
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    team = db.relationship('TeamOrganization')
    days = db.relationship('TrialDay', back_populates='trial', cascade='all, delete-orphan',
                           order_by='TrialDay.date, TrialDay.start_time, TrialDay.id')
    criteria = db.relationship('TrialCriterion', back_populates='trial', cascade='all, delete-orphan',
                               order_by='TrialCriterion.position, TrialCriterion.id')
    trialists = db.relationship('Trialist', back_populates='trial', cascade='all, delete-orphan',
                                order_by='Trialist.name')
    assessors = db.relationship('TrialAssessor', back_populates='trial', cascade='all, delete-orphan',
                                order_by='TrialAssessor.name')

    @property
    def status_label(self):
        return self.STATUS_LABELS.get(self.status, self.status)

    @property
    def team_list(self):
        return [t.strip() for t in (self.teams or '').split(',') if t.strip()]

    @property
    def open_days(self):
        return [d for d in self.days if not d.invite_only]


class TrialDay(db.Model):
    __tablename__ = 'trial_day'

    id = db.Column(db.Integer, primary_key=True)
    team_organization_id = db.Column(db.Integer, db.ForeignKey('team_organization.id'), nullable=False, index=True)
    trial_id = db.Column(db.Integer, db.ForeignKey('trial.id', ondelete='CASCADE'), nullable=False, index=True)
    date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time)
    end_time = db.Column(db.Time)
    location = db.Column(db.String(200))
    invite_only = db.Column(db.Boolean, nullable=False, default=False, server_default=db.false())
    info = db.Column(db.Text)           # for trialists: where to meet, what to bring
    coach_notes = db.Column(db.Text)    # leaders only
    show_plan = db.Column(db.Boolean, nullable=False, default=False, server_default=db.false())
    # How many of each; group_names renames some: {"1": "Red", "201": "Sharks"}
    group_count = db.Column(db.Integer, nullable=False, default=0, server_default='0')
    fmp_groups = db.Column(db.Integer, nullable=False, default=0, server_default='0')
    mmp_groups = db.Column(db.Integer, nullable=False, default=0, server_default='0')
    team_count = db.Column(db.Integer, nullable=False, default=0, server_default='0')
    mini_count = db.Column(db.Integer, nullable=False, default=0, server_default='0')
    group_names = db.Column(db.JSON)

    trial = db.relationship('Trial', back_populates='days')
    activities = db.relationship('TrialActivity', back_populates='day', cascade='all, delete-orphan',
                                 order_by='TrialActivity.position, TrialActivity.id')
    signups = db.relationship('TrialSignup', back_populates='day', cascade='all, delete-orphan')
    assignments = db.relationship('TrialAssignment', back_populates='day', cascade='all, delete-orphan')
    scans = db.relationship('TrialScan', back_populates='day', cascade='all, delete-orphan',
                            order_by='TrialScan.id')
    scores = db.relationship('TrialScore', cascade='all, delete-orphan')
    assessor_notes = db.relationship('TrialNote', cascade='all, delete-orphan')

    @property
    def label(self):
        return self.date.strftime('%a %-d %b')

    @property
    def times(self):
        return '–'.join(t.strftime('%H:%M') for t in (self.start_time, self.end_time) if t)

    def groups_in(self, split):
        """A split's group numbers, including any someone is still in."""
        used = {s.group_in(split) for s in self.signups} - {None}

        def run(base, count, end):
            return list(range(base + 1, max([base + (count or 0)] + [n for n in used if base < n < end]) + 1))
        if split == 'matchup':
            return run(FMP_BASE, self.fmp_groups, MMP_BASE) + run(MMP_BASE, self.mmp_groups, 200)
        if split == 'teams':
            return run(200, self.team_count, 300)
        if split == 'minis':
            return run(300, self.mini_count, 400)
        return run(0, self.group_count, 100)

    @property
    def groups(self):
        """Every group number, whichever way they're split."""
        return [n for key, _, _ in SPLITS for n in self.groups_in(key)]

    @property
    def splits(self):
        """The splits with groups made: [(key, label, [number])]."""
        return [(key, label, numbers) for key, label, _ in SPLITS if (numbers := self.groups_in(key))]

    @property
    def items(self):
        """The run sheet's own lines; a block's stations are under the block."""
        return [a for a in self.activities if a.parent_id is None]

    @property
    def in_order(self):
        """Everything on the run sheet, stations straight after their block."""
        return [a for item in self.items for a in (item, *item.stations)]

    @property
    def watched(self):
        return [a for a in self.in_order if a.watched]

    @property
    def on_paper(self):
        """What a sheet can be for: anything watched, or a block's round."""
        return [a for a in self.in_order if a.watched or (a.is_block and a.stations)]

    @property
    def verdict_question(self):
        """What an assessor's yes / maybe / no answers."""
        if not self.invite_only and any(d.invite_only and d.date > self.date for d in self.trial.days):
            return 'Invite to the closed trial?'
        return 'Offer a place?'

    def group_name(self, number):
        if not number or number in SPLIT_BASE.values():
            return 'Everyone'
        name = (self.group_names or {}).get(str(number))
        if name:
            return name
        if split_of(number) == 'matchup':
            base, word = (MMP_BASE, 'MMP') if number > MMP_BASE else (FMP_BASE, 'FMP')
            alone = sum(1 for n in self.groups_in('matchup') if (n > MMP_BASE) == (number > MMP_BASE)) == 1
            return word if alone else f'{word} {number - base}'
        if number > 300:
            return f'Mini {number - 300}'
        return f'Team {number - 200}' if number > 200 else f'Group {number}'

    @property
    def coming(self):
        return [s for s in self.signups if s.status == 'going']

    @property
    def run_sheet(self):
        """[(start time or None, activity)], timed from the day's start."""
        at = datetime.combine(self.date, self.start_time) if self.start_time else None
        rows = []
        for activity in self.items:
            rows.append((at.time() if at else None, activity))
            if at:
                at += timedelta(minutes=activity.total_minutes)
        return rows

    def turns(self, block):
        """How the groups go round a block of stations, so that each group
        does every station once: [(start time or None, [(station, [group]), ...])].
        With more groups than stations, neighbours share one."""
        stations, groups = block.stations, self.groups_in(block.split)
        count = len(stations)
        first = [i if len(groups) <= count else i * count // len(groups) for i in range(len(groups))]
        start = next((at for at, a in self.run_sheet if a is block), None)
        at = datetime.combine(self.date, start) if start else None
        rows = []
        for turn in range(count):
            rows.append((at.time() if at else None, [
                (station, [g for g, f in zip(groups, first) if (f + turn) % count == n])
                for n, station in enumerate(stations)]))
            if at:
                at += timedelta(minutes=(block.minutes or 0) + (block.swap_minutes or 0))
        return rows

    def rounds_of(self, activity):
        """A game's rotation: [(start time or None, [(pitch, team, team)],
        [teams sitting out])] for each round."""
        start = next((at for at, a in self.run_sheet if a is activity), None)
        at = datetime.combine(self.date, start) if start else None
        rows, teams = [], self.groups_in(activity.split)
        for row in (activity.fixtures or {}).get('games', []):
            games = [(pitch, *game) for pitch, game in enumerate(row, start=1) if game]
            playing = {t for _, a, b in games for t in (a, b)}
            rows.append((at.time() if at else None, games, [t for t in teams if t not in playing]))
            if at:
                at += timedelta(minutes=(activity.minutes or 0) + (activity.swap_minutes or 0))
        return rows

    @property
    def starts(self):
        """{(activity id, group number or None): start time}. Groups reach a
        station at different times; everything else has one time."""
        found = {}
        for at, activity in self.run_sheet:
            found[(activity.id, None)] = at
            for turn_at, row in (self.turns(activity) if activity.is_block else []):
                for station, groups in row:
                    found.setdefault((station.id, None), at)
                    found.update({(station.id, g): turn_at for g in groups})
        return found

    @property
    def planned_minutes(self):
        return sum(a.total_minutes for a in self.items)

    @property
    def available_minutes(self):
        if not (self.start_time and self.end_time):
            return None
        return ((self.end_time.hour * 60 + self.end_time.minute)
                - (self.start_time.hour * 60 + self.start_time.minute))


class TrialActivity(db.Model):
    __tablename__ = 'trial_activity'
    KINDS = [('drill', 'Drill', 'bi-clipboard2-check'), ('game', 'Game', 'bi-disc'),
             ('test', 'Test', 'bi-stopwatch'), ('warmup', 'Warm-up', 'bi-activity'),
             ('talk', 'Talk', 'bi-megaphone'), ('break', 'Break', 'bi-cup-hot')]
    BLOCK = 'stations'
    KIND_KEYS = [k for k, _, _ in KINDS]

    id = db.Column(db.Integer, primary_key=True)
    team_organization_id = db.Column(db.Integer, db.ForeignKey('team_organization.id'), nullable=False, index=True)
    day_id = db.Column(db.Integer, db.ForeignKey('trial_day.id', ondelete='CASCADE'), nullable=False, index=True)
    position = db.Column(db.Integer, nullable=False, default=0)
    kind = db.Column(db.String(10), nullable=False, default='drill')
    title = db.Column(db.String(120), nullable=False)
    minutes = db.Column(db.Integer)          # each turn at stations, each game on pitches
    swap_minutes = db.Column(db.Integer)     # between turns or games
    split = db.Column(db.String(10), nullable=False, default='groups', server_default='groups')  # see SPLITS
    # A game's rotation, if it has one: `filmed` lists pitch numbers from 1
    pitches = db.Column(db.Integer)
    rounds = db.Column(db.Integer)
    filmed = db.Column(db.JSON)
    fixtures = db.Column(db.JSON)
    parent_id = db.Column(db.Integer, db.ForeignKey('trial_activity.id', ondelete='CASCADE'), index=True)
    saved_drill_id = db.Column(db.Integer, db.ForeignKey('saved_drill.id', ondelete='SET NULL'), index=True)
    look_for = db.Column(db.Text)            # for assessors
    # Set for an item with a result to write down, e.g. 's' or 'out of 10'
    result_unit = db.Column(db.String(20))
    lower_is_better = db.Column(db.Boolean, nullable=False, default=False, server_default=db.false())

    day = db.relationship('TrialDay', back_populates='activities')
    saved_drill = db.relationship('SavedDrill')
    results = db.relationship('TrialResult', back_populates='activity', cascade='all, delete-orphan')
    drill_notes = db.relationship('TrialDrillNote', back_populates='activity', cascade='all, delete-orphan')
    assignments = db.relationship('TrialAssignment', back_populates='activity', cascade='all, delete-orphan')
    scans = db.relationship('TrialScan', back_populates='activity')  # kept if the item goes

    stations = db.relationship('TrialActivity', cascade='all', order_by='TrialActivity.position, TrialActivity.id',
                               back_populates='parent')
    parent = db.relationship('TrialActivity', remote_side=[id], back_populates='stations')

    @property
    def is_block(self):
        return self.kind == self.BLOCK

    @property
    def has_games(self):
        return self.kind == 'game' and bool(self.pitches) and not self.parent_id

    @property
    def filmed_pitches(self):
        return [p for p in self.filmed or [] if p <= (self.pitches or 0)]

    def pitch_name(self, number):
        return f'Pitch {number}' + (' (filmed)' if number in self.filmed_pitches else '')

    @property
    def split_used(self):
        """A station's people are split however its block is."""
        return self.parent.split if self.parent else self.split

    @property
    def total_minutes(self):
        if not (self.is_block or self.has_games):
            return self.minutes or 0
        turns = len(self.stations) if self.is_block else self.rounds or 0
        return turns * (self.minutes or 0) + max(turns - 1, 0) * (self.swap_minutes or 0)

    @property
    def watched(self):
        """Something assessors watch, so it gets a sheet of its own."""
        return self.kind in ('drill', 'game', 'test') or bool(self.result_unit)

    @property
    def icon(self):
        return 'bi-arrow-repeat' if self.is_block else next((i for k, _, i in self.KINDS if k == self.kind), 'bi-dot')


class TrialCriterion(db.Model):
    __tablename__ = 'trial_criterion'

    id = db.Column(db.Integer, primary_key=True)
    team_organization_id = db.Column(db.Integer, db.ForeignKey('team_organization.id'), nullable=False, index=True)
    trial_id = db.Column(db.Integer, db.ForeignKey('trial.id', ondelete='CASCADE'), nullable=False, index=True)
    position = db.Column(db.Integer, nullable=False, default=0)
    name = db.Column(db.String(60), nullable=False)
    description = db.Column(db.String(300))

    trial = db.relationship('Trial', back_populates='criteria')
    scores = db.relationship('TrialScore', back_populates='criterion', cascade='all, delete-orphan')


class Trialist(db.Model):
    __tablename__ = 'trialist'
    MATCHUPS = [('female', 'Female matching'), ('male', 'Male matching')]
    POSITIONS = [('handler', 'Handler'), ('cutter', 'Cutter'), ('both', 'Both / not sure')]
    OUTCOMES = [('offer', 'Offer a place'), ('maybe', 'Maybe'), ('no', 'Not this time')]
    OUTCOME_LABELS = dict(OUTCOMES)
    TIERS = [1, 2, 3]

    id = db.Column(db.Integer, primary_key=True)
    team_organization_id = db.Column(db.Integer, db.ForeignKey('team_organization.id'), nullable=False, index=True)
    trial_id = db.Column(db.Integer, db.ForeignKey('trial.id', ondelete='CASCADE'), nullable=False, index=True)
    access_code = db.Column(db.String(20), nullable=False, unique=True, default=new_code)
    name = db.Column(db.String(100), nullable=False)
    # The shirt they'll wear. Two people can turn up in the same number.
    shirt = db.Column('bib', db.Integer)
    matchup = db.Column(db.String(10))
    position = db.Column(db.String(10))
    in_club = db.Column(db.Boolean, nullable=False, default=False, server_default=db.false())  # plays for the club now
    # Leaders only: never shown to guest assessors
    email = db.Column(db.String(120))
    phone = db.Column(db.String(40))
    emergency_contact = db.Column(db.String(200))
    experience = db.Column(db.Text)
    needs = db.Column(db.Text)               # injuries, access needs: anything coaches should know
    # The decision. `private_note` is for leaders; `feedback` goes to the
    # trialist with the outcome once the trial's results are released.
    outcome = db.Column(db.String(10))
    outcome_team = db.Column(db.String(60))
    tier = db.Column(db.Integer)             # leaders' own ranking, 1 is best
    private_note = db.Column(db.Text)
    work_on = db.Column(db.Text)             # shown to them with an invitation to a closed trial
    feedback = db.Column(db.Text)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    trial = db.relationship('Trial', back_populates='trialists')
    signups = db.relationship('TrialSignup', back_populates='trialist', cascade='all, delete-orphan')
    scores = db.relationship('TrialScore', back_populates='trialist', cascade='all, delete-orphan')
    notes = db.relationship('TrialNote', back_populates='trialist', cascade='all, delete-orphan',
                            order_by='TrialNote.day_id, TrialNote.author_name')
    drill_notes = db.relationship('TrialDrillNote', back_populates='trialist', cascade='all, delete-orphan')
    results = db.relationship('TrialResult', back_populates='trialist', cascade='all, delete-orphan')

    @property
    def shirt_shown(self):
        return '' if self.shirt is None else str(self.shirt)

    @property
    def matchup_short(self):
        return {'female': 'FMP', 'male': 'MMP'}.get(self.matchup, '')

    @property
    def position_label(self):
        return dict(self.POSITIONS).get(self.position, '')

    @property
    def outcome_label(self):
        return self.OUTCOME_LABELS.get(self.outcome, '')

    @property
    def code_shown(self):
        return show_code(self.access_code)

    def signup_for(self, day_id):
        return next((s for s in self.signups if s.day_id == day_id), None)


class TrialSignup(db.Model):
    __tablename__ = 'trial_signup'
    STATUS_LABELS = {'invited': 'Invited', 'going': 'Coming', 'not_going': "Can't come"}

    id = db.Column(db.Integer, primary_key=True)
    team_organization_id = db.Column(db.Integer, db.ForeignKey('team_organization.id'), nullable=False, index=True)
    trialist_id = db.Column(db.Integer, db.ForeignKey('trialist.id', ondelete='CASCADE'), nullable=False, index=True)
    day_id = db.Column(db.Integer, db.ForeignKey('trial_day.id', ondelete='CASCADE'), nullable=False, index=True)
    status = db.Column(db.String(10), nullable=False, default='going')
    attended = db.Column(db.Boolean, nullable=False, default=False, server_default=db.false())
    group = db.Column('group_number', db.Integer)
    match_group = db.Column(db.Integer)
    team = db.Column('team_number', db.Integer)
    mini_team = db.Column(db.Integer)

    trialist = db.relationship('Trialist', back_populates='signups')
    day = db.relationship('TrialDay', back_populates='signups')

    __table_args__ = (db.UniqueConstraint('trialist_id', 'day_id', name='uq_trial_signup'),)

    @property
    def status_label(self):
        return self.STATUS_LABELS.get(self.status, self.status)

    def group_in(self, split):
        return getattr(self, next(attr for key, _, attr in SPLITS if key == split))

    def put_in(self, split, number):
        setattr(self, next(attr for key, _, attr in SPLITS if key == split), number)

    @property
    def numbers(self):
        """Every group they're in, one per split at most."""
        return [n for n in (self.group, self.match_group, self.team, self.mini_team) if n]


class TrialAssessor(db.Model):
    __tablename__ = 'trial_assessor'

    id = db.Column(db.Integer, primary_key=True)
    team_organization_id = db.Column(db.Integer, db.ForeignKey('team_organization.id'), nullable=False, index=True)
    trial_id = db.Column(db.Integer, db.ForeignKey('trial.id', ondelete='CASCADE'), nullable=False, index=True)
    access_code = db.Column(db.String(20), nullable=False, unique=True, default=new_code)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120))
    active = db.Column(db.Boolean, nullable=False, default=True, server_default=db.true())
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    trial = db.relationship('Trial', back_populates='assessors')

    @property
    def code_shown(self):
        return show_code(self.access_code)


class TrialScore(db.Model):
    __tablename__ = 'trial_score'

    id = db.Column(db.Integer, primary_key=True)
    team_organization_id = db.Column(db.Integer, db.ForeignKey('team_organization.id'), nullable=False, index=True)
    trialist_id = db.Column(db.Integer, db.ForeignKey('trialist.id', ondelete='CASCADE'), nullable=False, index=True)
    day_id = db.Column(db.Integer, db.ForeignKey('trial_day.id', ondelete='CASCADE'), nullable=False, index=True)
    criterion_id = db.Column(db.Integer, db.ForeignKey('trial_criterion.id', ondelete='CASCADE'),
                             nullable=False, index=True)
    author_key = db.Column(db.String(20), nullable=False)
    author_name = db.Column(db.String(100), nullable=False)
    score = db.Column(db.Integer, nullable=False)  # 1 to 5
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    trialist = db.relationship('Trialist', back_populates='scores')
    criterion = db.relationship('TrialCriterion', back_populates='scores')

    __table_args__ = (db.UniqueConstraint('trialist_id', 'day_id', 'criterion_id', 'author_key',
                                          name='uq_trial_score'),)


class TrialNote(db.Model):
    __tablename__ = 'trial_note'
    VERDICTS = [('yes', 'Yes'), ('maybe', 'Maybe'), ('no', 'No')]
    VERDICT_LABELS = dict(VERDICTS)

    id = db.Column(db.Integer, primary_key=True)
    team_organization_id = db.Column(db.Integer, db.ForeignKey('team_organization.id'), nullable=False, index=True)
    trialist_id = db.Column(db.Integer, db.ForeignKey('trialist.id', ondelete='CASCADE'), nullable=False, index=True)
    day_id = db.Column(db.Integer, db.ForeignKey('trial_day.id', ondelete='CASCADE'), nullable=False, index=True)
    author_key = db.Column(db.String(20), nullable=False)
    author_name = db.Column(db.String(100), nullable=False)
    body = db.Column(db.Text)
    standout = db.Column(db.Boolean, nullable=False, default=False, server_default=db.false())
    verdict = db.Column(db.String(10))
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    trialist = db.relationship('Trialist', back_populates='notes')
    day = db.relationship('TrialDay', overlaps='assessor_notes')

    __table_args__ = (db.UniqueConstraint('trialist_id', 'day_id', 'author_key', name='uq_trial_note'),)


class TrialDrillNote(db.Model):
    __tablename__ = 'trial_drill_note'

    id = db.Column(db.Integer, primary_key=True)
    team_organization_id = db.Column(db.Integer, db.ForeignKey('team_organization.id'), nullable=False, index=True)
    trialist_id = db.Column(db.Integer, db.ForeignKey('trialist.id', ondelete='CASCADE'), nullable=False, index=True)
    activity_id = db.Column(db.Integer, db.ForeignKey('trial_activity.id', ondelete='CASCADE'),
                            nullable=False, index=True)
    author_key = db.Column(db.String(20), nullable=False)
    author_name = db.Column(db.String(100), nullable=False)
    body = db.Column(db.Text, nullable=False)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    trialist = db.relationship('Trialist', back_populates='drill_notes')
    activity = db.relationship('TrialActivity', back_populates='drill_notes')

    __table_args__ = (db.UniqueConstraint('trialist_id', 'activity_id', 'author_key', name='uq_trial_drill_note'),)


class TrialResult(db.Model):
    __tablename__ = 'trial_result'

    id = db.Column(db.Integer, primary_key=True)
    team_organization_id = db.Column(db.Integer, db.ForeignKey('team_organization.id'), nullable=False, index=True)
    trialist_id = db.Column(db.Integer, db.ForeignKey('trialist.id', ondelete='CASCADE'), nullable=False, index=True)
    activity_id = db.Column(db.Integer, db.ForeignKey('trial_activity.id', ondelete='CASCADE'),
                            nullable=False, index=True)
    value = db.Column(db.Float, nullable=False)
    author_name = db.Column(db.String(100), nullable=False)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    trialist = db.relationship('Trialist', back_populates='results')
    activity = db.relationship('TrialActivity', back_populates='results')

    __table_args__ = (db.UniqueConstraint('trialist_id', 'activity_id', name='uq_trial_result'),)


class TrialAssignment(db.Model):
    __tablename__ = 'trial_assignment'
    EVERYONE, NOBODY = 0, -1  # nobody: sitting this item out, whatever they do all day
    PITCH = 1000              # 1001 on a game means they stay at its pitch 1

    id = db.Column(db.Integer, primary_key=True)
    team_organization_id = db.Column(db.Integer, db.ForeignKey('team_organization.id'), nullable=False, index=True)
    day_id = db.Column(db.Integer, db.ForeignKey('trial_day.id', ondelete='CASCADE'), nullable=False, index=True)
    # None: the group they go round with, unless there's a row for the item
    # itself. A row for one station means they stay there while groups come to
    # them; one for the whole block means they go round with that group.
    activity_id = db.Column(db.Integer, db.ForeignKey('trial_activity.id', ondelete='CASCADE'), index=True)
    author_key = db.Column(db.String(20), nullable=False)
    group = db.Column('group_number', db.Integer, nullable=False, default=EVERYONE)

    day = db.relationship('TrialDay', back_populates='assignments')
    activity = db.relationship('TrialActivity', back_populates='assignments')


class TrialScan(db.Model):
    """A filled-in sheet, photographed or scanned. Kept in the database like
    the site's other pictures, so it survives redeploys."""
    __tablename__ = 'trial_scan'

    id = db.Column(db.Integer, primary_key=True)
    team_organization_id = db.Column(db.Integer, db.ForeignKey('team_organization.id'), nullable=False, index=True)
    day_id = db.Column(db.Integer, db.ForeignKey('trial_day.id', ondelete='CASCADE'), nullable=False, index=True)
    activity_id = db.Column(db.Integer, db.ForeignKey('trial_activity.id', ondelete='SET NULL'), index=True)
    author_key = db.Column(db.String(20), nullable=False)  # whose notes they are
    author_name = db.Column(db.String(100), nullable=False)
    group = db.Column('group_number', db.Integer)
    other_group = db.Column(db.Integer)      # the other team, on a sheet for one game
    uploaded_by = db.Column(db.String(100), nullable=False)
    mime_type = db.Column(db.String(50), nullable=False)
    data = db.deferred(db.Column(db.Text, nullable=False))  # base64
    typed_up = db.Column(db.Boolean, nullable=False, default=False, server_default=db.false())
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    day = db.relationship('TrialDay', back_populates='scans')
    activity = db.relationship('TrialActivity', back_populates='scans')

    @property
    def groups_text(self):
        """The groups on it, as the scoring page's filter has them: '201 202'."""
        return ' '.join(str(g) for g in (self.group, self.other_group) if g)

    @property
    def is_pdf(self):
        return self.mime_type == 'application/pdf'
