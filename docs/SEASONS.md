# Seasons and squads

A club runs one season a year: a calendar year ("2026") by default, or
across new year ("2027/28", October to September, say) once its dates are
set that way. Each season keeps its own
games, tournaments, sessions and roster, so starting a new season never
deletes anything.

## What you see

Pages show the **current season** unless you pick another one from the
season menu (the calendar badge at the top right). Pick **All time** to see
everything. Your choice is remembered until you change it. While you're
looking at another season, a banner offers a link back to the current one.

Season scoping applies to the homepage numbers, the stats pages and CSV
export, the games, tournaments and sessions lists, and the team roster.
Player pages show a row per season plus career totals.

## Starting a new season

Team settings → **Seasons & squads** → **Start <year> season**:

1. Set the dates (1 January to 31 December by default).
2. Untick anyone who isn't carrying on. You can change each player's squad,
   shirt number and position for the new season.
3. Save. The new season becomes current. Players who were unticked are
   marked as having left last season's roster and are no longer active, so
   game-day pickers and sign-ups skip them. They keep their account and can
   still see their past seasons.

**Until you start it.** An event dated after the current season ends (a
January tournament entered in December, say) goes into the next season,
which has no roster yet. Until it has one:

- its tournaments and games use the current season's roster and squads;
- it still shows on the home page, the game-day page and the sessions list.
  The games and tournaments lists stay with the season you're viewing and
  say how many they leave out;
- the numbers beside each name when picking a squad come from the season
  before, until the new one has a game or register of its own.

Changing a player on the next season's roster, or pressing **Make current**
on a season with no roster, first copies the current roster into it.

## Editing seasons

**Season dates.** Changing a season's dates moves every game, tournament
and session dated inside them into it (a tournament's games follow the
tournament). A season the new dates overlap is shortened to make room; one
they cover completely, or one left with nothing in it, is removed, unless
it's the current season or has a roster, in which case the change is
refused. New seasons, whether started from **Start new season** or made
automatically for a date no season covers, start on the same day as the
latest season and run a full year, so a club that sets its season to
October to September stays that way.

Every season, past ones included, stays editable: its dates, its roster
(squad, shirt, position, status: active, injured or left) and which season
is current. A season can be deleted only when it has no games, tournaments
or sessions.

New games, tournaments and sessions go into the season their date falls in.
If no season covers that year yet, one is created. Undated ones go into the
current season. A tournament's games follow its season and squad.

## Squads

Clubs with more than one team (e.g. 1s and 2s) can add squads. Squads share
the club's playbook, theory and drills, but each has its own roster for each
season, and games and tournaments can be assigned to a squad. The season
menu can then narrow pages to one squad. Deleting a squad keeps its players,
games and tournaments; they just no longer have a squad.

## For developers

- Models: `app/models/season.py` (`Season`, `Squad`, `SeasonRoster`);
  `season_id` on `game`, `tournament` and `session_plan`, `squad_id` on
  `game` and `tournament`. The `Tournament.season` text label is kept in
  step for older code.
- Logic: `app/utils/season.py`. `change_dates()` sets a season's dates and
  re-files rows with `refile()`; `shaped_dates()` gives a new season's
  dates (tests: `tests/test_season_dates.py`). Use `scope_games()`, `scope_tournaments()`,
  `scope_sessions()` and `season_players()` to follow the season switcher,
  with `ahead=True` on pages about what's on next. `roster_season()` says
  whose roster an event uses (tests: `tests/test_new_year.py`).
- Tests with events around today should call `stats_data.build_season()`,
  so they don't depend on the time of year they run.
- `Player.active` always means "on the current season's roster and hasn't
  left", so existing `active=True` queries offer this season's roster.
- Existing teams are set up the first time they're opened: a season for each
  year they have data in, rows put in their season, rosters filled from who
  played. To do it for every team up front, run `flask backfill-seasons`
  (safe to run more than once).
