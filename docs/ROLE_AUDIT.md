# Role audit (December 2026)

Does each role reach the parts of the site it should, and no more?

## How it was checked

- **A probe of every route as every role.** One fully used team
  (`tests/rich_data.py` with every feature switched on, plus a starter
  programme and a player's question), with one login per role: guest,
  the demo login, player (linked to a profile), stat taker, coach,
  captain, team admin, and a coach in player view. All 508 routes (618
  route/method pairs, about 5,000 requests) were opened or posted to by
  each login. The probe recorded the status, the redirect, the message
  shown and which database tables changed. The database was restored
  after any change.
- **A link pass.** For each role, every page they can open was scanned
  for links and form targets. Each one was checked against what that
  role is actually allowed to do. This catches buttons shown to people
  who will be refused, and actions a role is allowed but never offered.
- The 30 routes the probe couldn't reach (no matching test data) and
  every route with an inline check instead of a decorator were read by
  hand.

Role levels (`app/models/user.py`): guest 0, player 1, stat taker 2,
coach 3, captain = team admin 4, plus superadmin across teams.
`coach_required` lets in coach, captain and admin. `admin_required` lets
in captain and admin only.

## What's working

- **Guests and the demo login can't change team data.** The only writes
  are page-view bookkeeping: a clip's view count, a read mark on a
  Leadership post, and the standard fitness tests and check-in rubric
  being added the first time those pages open.
- **Players only change their own things:** RSVPs, availability, goals,
  their own fitness results, their own questions to the leaders,
  check-ins, "learned" and "read" marks, onboarding and the calendar
  link. Every attempt on someone else's data was refused.
- **Stat takers only change stats:** recording, undo, halftime and
  deleting a point. They can't reach rosters, sessions or settings.
- **Private player data stays private.** Coach feedback, reviews, goals,
  check-ins, fitness and full player stats pages are limited to the
  player and coaches. Draft plays and theory topics, unpublished session
  plans and season-plan sections stay hidden from players.
- **Player view matches a real player** on every route. The only
  differences come from the coach not having a player profile of their
  own. Previewing as another player saves nothing.
- **Site-wide tools are superadmin only:** backups, imports, sequences,
  adding, deleting and switching teams, sign-up links, the demo team.
  Team data export and deleting a team are captain/admin only.
- **User management:** coaches and above manage people below their own
  level only, and can't grant a role above their own.

## Fixed (decided: coaches manage clips, tags, points and RSVPs)

`tests/test_role_access.py` covers these (four of its five tests fail on the old code; the fifth checks stat takers and players are still refused).

| Change | Where |
|---|---|
| Clips, clip tags, annotation tags, points (add, edit, fix lineups, halftime), answering RSVPs for players, quick check-in and the throw maintenance tools are `coach_required` (were captain/admin only) | `app/routes/clip/clips.py`, `clip/tags.py`, `point.py`, `session.py`, `stat.py` |
| Coaches can delete a session, answer a session RSVP for a player, and delete any drill (sessions and games already worked this way); after finishing a point, coaches are offered "add the next point" | `app/routes/session.py`, `app/routes/stat.py` |
| Buttons for coach-level actions show to coaches: edit/delete game, assign tournament players, add session, add/edit drill, edit/delete player, clip edit/hide/delete, Manage tags, Answer for players. "Add Game" shows to stat takers, who may add games | templates under `game/`, `session/`, `team/`, `clip/` |
| Buttons a role would be refused are hidden: Game Day links and Record Stats for players, Add/Edit Point and Add/Edit/Delete Clip for anyone below coach, drill quick actions for non-coaches, the edit-players dialog for non-coaches | `game/detail.html`, `point/game_points.html`, `point/point_detail.html`, `clip/game_clips.html`, `clip/point_clips.html`, `session/drills/detail.html` |
| Player names link to a player's stats page only where the viewer may open it (coaches, or the player themselves); otherwise the name is plain text. New template helpers `stats_href()` and `can_see_player_stats()` | `app/routes/stats/player.py`, stats and profile templates |
| `/stats/api/player-stats` returns every player's row to coaches and only your own to anyone else; `/stats/api/player-connections-sankey/<id>` is coaches or your own | `app/routes/stats/api.py` |
| The clip delete forms on a game's and a point's clip lists had no CSRF token, so deleting there always failed | `clip/game_clips.html`, `clip/point_clips.html` |

Left as they were: captain/admin-only Discord, team name and crest,
team data export and delete, and editing other leaders' Leadership
posts. Attendance stays visible to the team. Coaches keep the Features
and Colours settings.

## Findings (before the fixes above)

### 1. Coach vs captain/admin is inconsistent (main finding)

Most coaching areas use `coach_required`. A few use `admin_required`,
which locks coaches out. Separately, many templates check
`current_user.is_admin` where the route checks `coach_required`, so
coaches don't see buttons for things they're allowed to do.

**Coaches are refused, and some pages still show them the button:**

| Area | Routes (`admin_required`) | Shown to coaches anyway? |
|---|---|---|
| Clips | add, edit, delete, hide, share flag (`app/routes/clip/clips.py`) | **Add Clip** on game and point clip lists, **Edit** on clip lists |
| Clip tags and annotation tags | all 10 routes (`app/routes/clip/tags.py`) | — |
| Points | add, edit, fix lineups, halftime (`app/routes/point.py`) | **Add Point**, **Edit Point** (game points list, point page) |
| RSVPs | answer for players, quick check-in (`app/routes/session.py`) | — |
| Throw maintenance | rebuild, mark breaks, recalculate distances (`app/routes/stat.py`) | — |

Meanwhile coaches *can* delete players, games and sessions, edit
rosters, take attendance and build clip playlists. **Stat takers** (a
lower role) can delete whole points and undo events, but coaches can't
add or edit a point. Coaches also see hidden clips and every
annotation, but can't edit a clip.

**Coaches are allowed, but the button is only shown to captains/admins:**

| Action | Route check | Template check |
|---|---|---|
| Edit / delete a game | `coach_required` | `is_admin` in `game/index.html` |
| Add session (on the Sessions page) | `coach_required` | `is_admin` in `session/index.html` |
| Add drill | `coach_required` | `is_admin` in `session/drills/list.html` |
| Edit player (profile menu) | `coach_required` | `is_admin` in `team/player_detail.html` |
| Delete player | `coach_required` | `is_admin` on the roster |
| Assign tournament players | `coach_required` | `is_admin` in `game/detail.html` |

**Decision needed:** should coaches manage clips, tags, points and
player RSVPs? Everything else suggests yes (`coach_required`). The
intentional captain/admin-only areas (Discord, team name and crest under
Teams, team data export and delete, editing other leaders' Leadership
posts) are consistent and look right.

### 2. Buttons shown to players and stat takers who are then refused

The server blocks these correctly. The UI just offers them:

- Game page: **Game Day dashboard** and **Game Day stats** links for
  players (stat taker and above only).
- Points list and point page: **Add Point**, **Edit**, **Delete**,
  **Record Stats** for players. Add/Edit for stat takers.
- Game and point clip lists: **Add Clip** and **Edit** for everyone.
- Stats page leaderboards link each name to that player's stats page,
  which a player may only open for themselves.

### 3. Team data any member can see (decisions)

- `GET /stats/api/player-stats` returns every player's full stats and
  ratings (PER and the rest) to anyone signed in to the team, guests
  included. The UI keeps full per-player stats to the player and
  coaches (the ratings page says "players only see their own"). No page
  calls this endpoint. Suggest making it coach-only or removing it.
- Attendance (`/sessions/attendance_analytics`,
  `/sessions/player_attendance/<id>`) shows every teammate's attendance
  rate to every member, guests included. Fine if intended.
- Coaches can change the team's Features switches and colours, while
  Discord and the team name are captain/admin. Fine if intended.

### Not role-related, found on the way

- `POST /points/edit/<id>` and `POST /stats/substitute_player/<id>` return a
  500 on a malformed request (missing fields), instead of a message.
