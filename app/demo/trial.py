"""The demo team's trials: one date played and scored, one coming up with its
groups made, and a closed one with invitations out, so every trials page has
something on it. Sign-ups are closed, as if everyone had come in from the
club's own form: it's here to show the planning and the assessing. Everyone here is made up: emails are @example.com and phone
numbers are from the range kept for made-up ones."""
import random
from datetime import datetime, time, timedelta

from app import db

# (name, shirt, matchup, position, how good they are 1-5, strongest, weakest,
#  on the roster already). Strongest and weakest are indexes into STARTER_CRITERIA.
TRIALISTS = [
    ('Zoe Carter', 2, 'female', 'cutter', 4.1, 1, 0, True),
    ('Oscar Novak', 19, 'male', 'handler', 3.6, 0, 4, True),
    ('Aisha Rahman', 23, 'female', 'both', 4.4, 3, 4, True),
    ('Ben Achterberg', 5, 'male', 'cutter', 3.0, 4, 3, True),
    ('Tilda Marsh', 41, 'female', 'handler', 4.6, 0, 2, False),
    ('Ravi Anand', 16, 'male', 'cutter', 4.5, 4, 0, False),
    ('Bronwyn Pryce', 6, 'female', 'cutter', 3.8, 2, 3, False),
    ('Mateo Silvestre', 33, 'male', 'handler', 4.2, 3, 2, False),
    ('Ines Valcourt', 20, 'female', 'cutter', 3.4, 4, 1, False),
    ('Finlay Dunmore', 13, 'male', 'cutter', 3.3, 2, 0, False),
    ('Chidi Ezeh', 44, 'male', 'both', 4.0, 5, 0, False),
    ('Saoirse Kinnane', 17, 'female', 'handler', 3.9, 5, 4, False),
    ('Leila Haddadi', 28, 'female', 'cutter', 2.7, 5, 1, False),
    ('Jude Pemberley', 1, 'male', 'handler', 2.8, 0, 2, False),
    ('Wren Hollis', 36, 'female', 'both', 3.1, 1, 3, False),
    ('Kofi Asante-Bell', 24, 'male', 'cutter', 3.7, 1, 5, False),
    ('Marta Zielna', 21, 'female', 'cutter', 4.0, 4, 3, False),
    ('Dylan Rusbridge', 42, 'male', 'cutter', 2.4, 4, 1, False),
    ('Noor Siddique-Lane', 32, 'female', 'handler', 3.5, 3, 2, False),
    ('Theo Lambrakis', 25, 'male', 'both', 3.4, 5, 3, False),
    ('Poppy Ashgrove', 29, 'female', 'cutter', 2.3, 5, 0, False),
    ('Anton Weisser', 38, 'male', 'handler', 3.2, 0, 5, False),
    ('Yuki Moriyama-Hall', 26, 'female', 'cutter', 3.6, 2, 0, False),
    ('Gabe Thornbury', 30, 'male', 'cutter', 2.9, 2, 1, False),
    ('Imani Crossfield', 40, 'female', 'both', 3.0, 1, 2, False),
    ('Louis Bramwell', 35, 'male', 'cutter', 3.8, 2, 3, False),
    ('Carys Penhallow', 37, 'female', 'handler', 2.6, 0, 4, False),
    ('Emre Kaplanoglu', 39, 'male', 'both', 2.5, 5, 4, False),
    # Signed up later: only down for the second date
    ('Hattie Greenlaw', 43, 'female', 'cutter', None, 1, 0, False),
    ('Nikolai Brandvold', 45, 'male', 'handler', None, 0, 2, False),
]
PLAYED = 28  # the first this many came to the first date

GUESTS = ['Alex Moreau', 'Nadia Clarke-Osei', 'Rob Finchley', 'Siobhan Tranter', 'Marcus Oyelaran']

# What an assessor writes about someone's best and weakest thing, by criterion
GOOD = [
    ['Lovely break-side flick, on demand.', 'Threw three different releases to beat the mark.',
     'Hit two long backhands in stride.', 'Throws held up in the wind.'],
    ['Sets the defender up before every cut.', 'Clears hard, which made space for everyone else.',
     'Timed the deep cut off the swing perfectly.', 'Always an option on the open side.'],
    ['Took away the under all session.', 'Two blocks, both from good position.',
     'Switched without being told.', 'Matched up with the best cutter and won it.'],
    ['Takes the easy reset instead of forcing it.', 'Saw the poach first and hit the free player.',
     'Slowed it down when the scrim got messy.', 'Rarely in a hurry with the disc.'],
    ['Quickest off the mark in the group.', 'Still sprinting in the last game.',
     'Changes direction without losing speed.', 'Got to a disc nobody else would have.'],
    ['First to help put the cones out.', 'Asked for feedback, then used it in the next game.',
     'Talks all the time on defence.', 'Picked the team up after a run of drops.'],
]
WORK = [
    ['Struggles to break a good mark.', 'Floats the flick when it needs to go further.',
     'Only looks for the backhand.'],
    ['Cuts into space someone else is using.', 'Stands still after a cut that isn\'t thrown to.',
     'Same cut every time, so easy to guard.'],
    ['Bites on the first fake.', 'Turns away from the disc when marking a deep cut.',
     'Gives too much cushion on the under.'],
    ['Held the disc past stall 7 a few times.', 'Goes for the big throw too early.',
     'Misses the reset under pressure.'],
    ['Faded in the second game.', 'Needs a few more steps to get up to speed.',
     'Fitness is the thing to build before the season.'],
    ['Went quiet after a mistake.', 'Needs to call out switches.',
     'Could talk more on the sideline.'],
]
WORK_ON = [
    'Breaking the mark with a low release.', 'Clearing out quickly when you don\'t get the disc.',
    'Holding your position on the first fake.', 'Looking for the reset before stall 5.',
    'Staying sharp in the last twenty minutes.', 'Talking to the players around you on defence.',
]
EXPERIENCE = [
    'Three seasons of mixed with my university team.', 'Two years at a club up north, just moved here.',
    'Played for five years, mostly as a handler.', 'One season of beach and a year of indoors.',
    'Came from netball two years ago and haven\'t looked back.', 'Went to two big tournaments last summer.',
]
NEEDS = {4: 'Rolled my ankle in the autumn. It\'s strapped, but fine to play.',
         13: 'Asthma: my inhaler is in the front of my bag.'}

CONES, ENDZONE = 'Under–deep', 'Endzone drill'


def _plan(day, drills, split):
    """The day's run sheet: warm-up, 3v3s, stations, a sprint, then scrims."""
    from app.models.trial import TrialActivity

    def add(kind, title, minutes, parent=None, **more):
        activity = TrialActivity(team_organization_id=day.team_organization_id, position=len(day.activities),
                                 kind=kind, title=title, minutes=minutes, parent=parent, **more)
        drill = drills.get(title)
        if drill is not None:
            activity.saved_drill_id = drill.id
        day.activities.append(activity)
        return activity

    add('talk', 'Welcome and shirt numbers', 10)
    add('warmup', 'Hex warm-up', 15)
    add('game', 'Mini 3v3s', 8, split='minis', pitches=4, rounds=3, swap_minutes=2,
        look_for='Who wants the disc? Who works hard off it?')
    add('break', 'Water', 5)
    block = add('stations', 'Drill stations', 15, split=split, swap_minutes=3)
    add('drill', 'Three-person mark', None, block, look_for='Do they break the mark, or only throw round it?')
    add('drill', CONES, None, block, look_for='Timing of the cut, and how sharply they turn.')
    add('drill', ENDZONE, None, block, look_for='Patience. Do they clear out for each other?')
    sprint = add('test', '40m sprint', 10, result_unit='s', lower_is_better=True, look_for='Best of two.')
    add('game', 'Scrims', 14, split='teams', pitches=2, rounds=3, swap_minutes=3, filmed=[1],
        look_for='Do the drills show up in a real game?')
    add('talk', 'Wrap-up and what happens next', 5)
    return block, sprint


def _assessors(day, block, leaders, guests):
    """One assessor at each station and one going round with each group, then
    one at each 3v3 pitch and one for each scrim team."""
    from app.models.trial import TrialAssignment

    def put(key, group, activity=None):
        day.assignments.append(TrialAssignment(team_organization_id=day.team_organization_id, author_key=key,
                                               group=group, activity=activity))
    stay, go_round = guests[:len(block.stations)], leaders + guests[len(block.stations):]
    for station, key in zip(block.stations, stay):
        put(key, TrialAssignment.EVERYONE, station)
    for group, key in zip(day.groups_in(block.split), go_round):
        put(key, group)
    everyone = leaders + guests
    minis = next(a for a in day.items if a.split == 'minis')
    for pitch, key in enumerate(everyone[:minis.pitches], start=1):
        put(key, TrialAssignment.PITCH + pitch, minis)
    for team, key in zip(day.groups_in('teams'), everyone):
        put(key, team)


def _score(trial, day, sprint, trialists, authors, rng):
    """What each assessor made of the first date."""
    from app.models.trial import TrialDrillNote, TrialNote, TrialResult, TrialScore

    team_id = trial.team_organization_id
    used = {}

    def line(bank, criterion):
        """The next remark about it, so they don't repeat until they run out."""
        lines = bank[criterion]
        key = (id(bank), criterion)
        used[key] = used.get(key, -1) + 1
        return lines[used[key] % len(lines)]

    scrims = next(a for a in day.items if a.split == 'teams')
    for n, (trialist, spec) in enumerate(zip(trialists, TRIALISTS[:PLAYED])):
        level, best, weakest = spec[4], spec[5], spec[6]
        # The head coach saw everyone; each guest most people
        watching = [author for a, author in enumerate(authors) if not a or rng.random() > 0.45]
        if len(watching) == 1:
            watching.append(authors[1 + n % (len(authors) - 1)])
        for a, (key, name) in enumerate(watching):
            by = {'team_organization_id': team_id, 'author_key': key, 'author_name': name}
            for c, criterion in enumerate(trial.criteria):
                wanted = level + (0.7 if c == best else -0.9 if c == weakest else 0) + rng.gauss(0, 0.45)
                trialist.scores.append(TrialScore(day_id=day.id, criterion=criterion,
                                                  score=min(5, max(1, round(wanted))), **by))
            view = level + rng.gauss(0, 0.3)
            # Two write about the day, another about the scrims
            body = line(GOOD, best) if a == n % len(watching) else line(WORK, weakest) if a == (n + 1) % len(watching) else None
            trialist.notes.append(TrialNote(day_id=day.id, body=body, standout=view > 4.3,
                                            verdict='yes' if view > 3.6 else 'maybe' if view > 2.8 else 'no', **by))
            if len(watching) > 2 and a == (n + 2) % len(watching):
                trialist.drill_notes.append(TrialDrillNote(
                    activity=scrims, body=line(GOOD if n % 3 else WORK, best if n % 3 else weakest),
                    **by))
        seconds = 6.5 - 0.15 * level + (-0.35 if best == 4 else 0.3 if weakest == 4 else 0) + rng.uniform(-0.15, 0.15)
        trialist.results.append(TrialResult(
            team_organization_id=team_id, activity=sprint, author_name=authors[1][1],
            value=round(seconds - (0.45 if trialist.matchup == 'male' else 0), 2)))


def build_trial(team_id, owner_id, demo_id, drills, today):
    """Make the trials. Dates are Saturdays either side of `today`."""
    from app.demo import OWNER_USERNAME
    from app.models.trial import Trial, TrialAssessor, TrialCriterion, TrialDay, Trialist, TrialSignup
    from app.utils.trial_games import refresh_games
    from app.utils.trials import STARTER_CRITERIA, split_groups

    rng = random.Random(17)
    first = today - timedelta(days=(today.weekday() - 5) % 7 or 7)  # the last Saturday before today
    dates = [first, first + timedelta(days=14), first + timedelta(days=21)]
    trial = Trial(
        team_organization_id=team_id, name=f'Kites Trials {dates[-1].year}', status='closed', created_by_id=owner_id,
        teams='Kites 1, Kites 2', created_at=datetime.combine(today - timedelta(days=35), time(12, 0)),
        description='You can come to one open date or both, and everyone who comes gets feedback.\n\n'
                    '**Bring** water, studs, and a light and a dark top.')
    trial.criteria = [TrialCriterion(team_organization_id=team_id, position=i, name=name, description=text)
                      for i, (name, text) in enumerate(STARTER_CRITERIA)]
    trial.assessors = [TrialAssessor(team_organization_id=team_id, name=name) for name in GUESTS]
    trial.days = [TrialDay(
        team_organization_id=team_id, date=on, start_time=time(10, 0), end_time=time(13, 0),
        location='Riverside Park', invite_only=i == 2, show_plan=i < 2,
        info='Meet by the clubhouse at 9:45.' if i < 2 else 'Two scrims, then a chat with everyone.')
        for i, on in enumerate(dates)]
    played, coming, closed = trial.days
    played.coach_notes = 'Pitch 1 is the filmed one: the camera goes on the clubhouse balcony.'

    trialists = []
    for i, (name, shirt, matchup, position, _, _, _, in_club) in enumerate(TRIALISTS):
        email = '.'.join(name.lower().replace('-', '').split()) + '@example.com'
        trialists.append(Trialist(
            team_organization_id=team_id, name=name, shirt=shirt, matchup=matchup, position=position,
            in_club=in_club, email=email, phone=f'07700 900{100 + i}',
            emergency_contact=f'Next of kin, 07700 900{200 + i}',
            experience='Played for the Kites last season.' if in_club else EXPERIENCE[i % len(EXPERIENCE)],
            needs=NEEDS.get(i)))
    trial.trialists = trialists
    db.session.add(trial)
    db.session.flush()

    def sign_up(trialist, day, status, attended=False):
        db.session.add(TrialSignup(team_organization_id=team_id, trialist=trialist, day=day, status=status,
                                   attended=attended))

    for i, trialist in enumerate(trialists):
        if i < PLAYED:
            sign_up(trialist, played, 'going', attended=True)
        if i >= PLAYED or i % 9 not in (2, 7):  # most come back for the second
            sign_up(trialist, coming, 'not_going' if i in (13, 23) else 'going')

    leaders = [f'u{owner_id}', f'u{demo_id}']
    guests = [f'a{a.id}' for a in sorted(trial.assessors, key=lambda a: a.id)]
    sprint = None
    for day, split in ((played, 'groups'), (coming, 'matchup')):
        block, test = _plan(day, drills, split)
        db.session.flush()
        split_groups(day, split, *((3,) if split == 'groups' else (2, 2)))
        split_groups(day, 'minis', 8)
        split_groups(day, 'teams', 4)
        day.group_names = {'201': 'Red', '202': 'Blue', '203': 'Green', '204': 'Yellow'}
        _assessors(day, block, leaders, guests)
        refresh_games(day)
        sprint = sprint or test
    db.session.flush()

    names = {a.id: a.name for a in trial.assessors}
    _score(trial, played, sprint, trialists,
           [(leaders[0], OWNER_USERNAME)] + [(key, names[int(key[1:])]) for key in guests], rng)

    # The leaders have started deciding; nothing's been sent out yet
    for i, trialist in enumerate(trialists[:PLAYED]):
        level, best, weakest = TRIALISTS[i][4:7]
        trialist.tier = 1 if level >= 4 else 2 if level >= 3.4 else 3
        if level >= 4.4:
            trialist.outcome, trialist.outcome_team = 'offer', 'Kites 1'
            trialist.private_note = 'Agreed by everyone. Offer as soon as the closed trial is done.'
        elif level >= 4:
            trialist.outcome = 'maybe'
            trialist.private_note = 'Close. Match up with a Kites 1 player at the closed trial.'
        elif level < 2.6:
            trialist.outcome = 'no'
            trialist.feedback = ('Thanks for coming, it was great to have you there. What stood out: '
                                 f'{GOOD[best][0][0].lower()}{GOOD[best][0][1:]} Something to work on: '
                                 f'{WORK_ON[weakest][0].lower()}{WORK_ON[weakest][1:]} Please come along to our '
                                 'open training.')
        if trialist.tier < 3:
            trialist.work_on = WORK_ON[weakest]
            sign_up(trialist, closed, ('going', 'going', 'invited')[i % 3])
    db.session.flush()
    return trial
