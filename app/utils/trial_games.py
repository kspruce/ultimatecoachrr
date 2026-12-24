"""Games on pitches at a trial: who plays whom, where and when.

A game on the run sheet with `pitches` set is a rotation. Its draw is kept in
TrialActivity.fixtures, so a leader can change it by hand:
    {'games': [[[team, team] or None for each pitch] for each round],
     'for': what it was drawn from, 'seed': n, 'by_hand': bool}
and it's drawn again whenever what it was drawn from changes.
"""
import random

MAX_PITCHES, MAX_ROUNDS = 12, 20


def draw(teams, pitches, rounds, filmed=(), kinds=None, seed=0):
    """A rotation: every team on a filmed pitch if there's room for it, then
    even numbers of games, few rematches, and rests and pitches shared round.
    `filmed`: pitch numbers from 1. `kinds`: {team: anything}, to only have
    teams of the same kind meet. The same arguments always give the same draw."""
    kinds = kinds or {}
    teams = list(teams)
    rng = random.Random(f'{seed}-{teams}-{pitches}-{rounds}')
    size = max(1, rounds * pitches * len(teams))
    best = None
    for _ in range(max(25, min(250, 60000 // size))):
        games = _one_draw(teams, pitches, rounds, set(filmed), kinds, rng)
        cost = _cost(games, teams, set(filmed))
        if best is None or cost < best[0]:
            best = (cost, games)
    return _polish(best[1], teams, set(filmed), kinds, rng)


def _polish(games, teams, filmed, kinds, rng):
    """Swap teams between games for as long as it helps."""
    slots = [(r, p, side) for r, row in enumerate(games) for p, game in enumerate(row) if game for side in (0, 1)]
    cost = _cost(games, teams, filmed)
    if len(slots) < 4:
        return games
    for _ in range(max(200, min(1500, 60000 // len(slots)))):
        if cost[:3] == (0, 0, 0):
            break
        (r1, p1, s1), slot2 = rng.choice(slots), rng.choice(slots)
        r2, p2, s2 = slot2
        a = games[r1][p1][s1]
        b = rng.choice(teams) if rng.random() < 0.3 else games[r2][p2][s2]  # sometimes someone sitting out
        if a == b or kinds.get(a) != kinds.get(b):
            continue
        new = [[list(game) if game else None for game in row] for row in games]
        if b != games[r2][p2][s2]:
            new[r1][p1][s1] = b
        else:
            new[r1][p1][s1], new[r2][p2][s2] = b, a
        if any(len({t for g in new[r] if g for t in g}) < 2 * sum(1 for g in new[r] if g) for r in (r1, r2)):
            continue
        if (now := _cost(new, teams, filmed)) <= cost:
            games, cost = new, now
    return games


def _one_draw(teams, pitches, rounds, filmed, kinds, rng):
    played, seen_on_film = dict.fromkeys(teams, 0), dict.fromkeys(teams, 0)
    last, met, been = dict.fromkeys(teams, -1), {}, {}
    out = []
    # What to put first when choosing an opponent. No one order is always best,
    # so each attempt tries its own.
    even_first, fresh_first = rng.random() < 0.6, rng.random() < 0.5
    for number in range(rounds):
        free, found = set(teams), []

        def partner(a, to_film=False):
            def order(b):
                before, filmed_already = met.get(frozenset((a, b)), 0), to_film and seen_on_film[b] > 0
                rest = (played[b], before) if even_first else (before, played[b])
                keen = (before, filmed_already) if fresh_first else (filmed_already, before)
                return (*(keen if to_film else ()), *rest, last[b], rng.random())
            return min((b for b in free if b != a and kinds.get(b) == kinds.get(a)), key=order, default=None)

        def play(a, b, on_film):
            free.difference_update((a, b))
            found.append((a, b, on_film))

        def next_up(options):
            return min(options, key=lambda t: (played[t], last[t], rng.random()))
        # Teams still to be filmed first, two at a time where there are two
        for _ in filmed:
            waiting = [t for t in free if not seen_on_film[t]]
            while waiting and len(found) < pitches:
                a = next_up(waiting)
                b = partner(a, to_film=True)
                if b is not None:
                    play(a, b, True)
                    break
                waiting.remove(a)
        alone = set()
        while len(found) < pitches and free - alone:
            a = next_up(free - alone)
            b = partner(a)
            if b is None:
                alone.add(a)
            else:
                play(a, b, False)
        row, places = [None] * pitches, list(range(1, pitches + 1))
        for a, b, on_film in sorted(found, key=lambda g: (not g[2], seen_on_film[g[0]] + seen_on_film[g[1]])):
            place = min(places, key=lambda p: ((p in filmed) != (on_film or bool(filmed & set(places))),
                                               been.get((a, p), 0) + been.get((b, p), 0), p))
            places.remove(place)
            row[place - 1] = [a, b]
            met[frozenset((a, b))] = met.get(frozenset((a, b)), 0) + 1
            for t in (a, b):
                played[t] += 1
                last[t] = number
                been[(t, place)] = been.get((t, place), 0) + 1
                seen_on_film[t] += place in filmed
        out.append(row)
    return out


def _cost(games, teams, filmed):
    """Lower is better, in this order of importance."""
    played, on_film, met, been = dict.fromkeys(teams, 0), dict.fromkeys(teams, 0), {}, {}
    sat_out, rests = dict.fromkeys(teams, 0), 0
    for row in games:
        playing = set()
        for place, game in enumerate(row, start=1):
            if not game:
                continue
            met[frozenset(game)] = met.get(frozenset(game), 0) + 1
            for t in game:
                playing.add(t)
                played[t] += 1
                on_film[t] += place in filmed
                been[(t, place)] = been.get((t, place), 0) + 1
        for t in teams:
            sat_out[t] = 0 if t in playing else sat_out[t] + 1
            rests += max(0, sat_out[t] - 1)
    spread = lambda counts: max(counts.values()) - min(counts.values())  # noqa: E731
    return (sum(1 for n in on_film.values() if not n) if filmed else 0, spread(played),
            sum((n - 1) ** 2 for n in met.values()), rests, spread(on_film) if filmed else 0,
            sum(n * n for n in been.values()))


# ── Keeping a day's draws up to date ───────────────────────────────────────

def _kinds(day, split, teams):
    """{team: 'female' or 'male'} if FMPs and MMPs are in teams of their own,
    so they play their own. None if any team is mixed."""
    members = {t: set() for t in teams}
    for s in day.signups:
        if s.group_in(split) in members and s.trialist.matchup:
            members[s.group_in(split)].add(s.trialist.matchup)
    if any(len(m) != 1 for m in members.values()):
        return None
    kinds = {t: next(iter(m)) for t, m in members.items()}
    return kinds if len(set(kinds.values())) == 2 else None


def refresh_games(day, again=None):
    """Draw any games whose teams or pitches have changed, and `again`
    whatever. The titles of any that had been changed by hand."""
    lost = []
    for activity in day.activities:
        if not activity.has_games:
            activity.fixtures = None
            continue
        teams, old = day.groups_in(activity.split), activity.fixtures or {}
        kinds = _kinds(day, activity.split, teams)
        basis = [teams, activity.pitches, activity.rounds, [kinds[t] for t in teams] if kinds else None]
        if activity is not again and old.get('for') == basis and (
                old.get('by_hand') or old.get('filmed') == activity.filmed_pitches):
            continue
        seed = old.get('seed', 0) + (activity is again)
        activity.fixtures = {
            'games': draw(teams, activity.pitches, activity.rounds, activity.filmed_pitches, kinds, seed)
            if len(teams) > 1 else [],
            'for': basis, 'filmed': activity.filmed_pitches, 'seed': seed, 'by_hand': False}
        if old.get('by_hand') and activity is not again:
            lost.append(activity.title)
    return lost


def game_problems(day, activity):
    """What a leader should know about a rotation, in words."""
    teams, out = day.groups_in(activity.split), []
    if len(teams) < 2:
        return out
    names = lambda found: ', '.join(day.group_name(t) for t in found)  # noqa: E731
    played, on_film = dict.fromkeys(teams, 0), set()
    for number, (_, games, _) in enumerate(day.rounds_of(activity), start=1):
        now = [t for _, a, b in games for t in (a, b)]
        twice = sorted({t for t in now if now.count(t) > 1})
        if twice:
            out.append(f'Round {number}: {names(twice)} down for more than one game at once.')
        for pitch, a, b in games:
            for t in (a, b):
                played[t] = played.get(t, 0) + 1
                if pitch in activity.filmed_pitches:
                    on_film.add(t)
    idle = [t for t in teams if not played[t]]
    if idle:
        out.append(f'No games yet for {names(idle)}. Add a round or a pitch.')
    missed = [t for t in teams if t not in on_film]
    if activity.filmed_pitches and missed:
        out.append(f'Not on a filmed pitch: {names(missed)}. Add a round, or film another pitch.')
    counts = {n for t, n in played.items() if n}
    if len(counts) > 1:
        fewest = [t for t in teams if played[t] == min(counts)]
        out.append(f'{names(fewest)} play{"s" if len(fewest) == 1 else ""} {min(counts)}, others up to {max(counts)}.')
    unplaced = sum(1 for s in day.signups if (s.attended or s.status == 'going') and not s.group_in(activity.split))
    if unplaced:
        out.append(f"{unplaced} {'person isn' if unplaced == 1 else 'people aren'}'t in a team.")
    return out
