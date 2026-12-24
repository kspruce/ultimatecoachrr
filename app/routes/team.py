from flask import Blueprint, render_template, redirect, url_for, flash, request, abort, current_app, send_file, jsonify
from flask_login import login_required, current_user, logout_user
from flask_wtf import FlaskForm
from sqlalchemy import text
from app import db
from app.models.player import Player
from app.models.user import User
from app.models.team_membership import TeamMembership
from app.forms.team import PlayerForm, PlayerFilterForm
from app.models.point import LineUp, Point
from app.models.throws import Throw
from app.stats.throw_rebuild import rebuild_throws
from app.models.event import Event, Pull
from app.models.scouting import OpponentPlayer
from app.models.session import Attendance, SessionRSVP
from app.models.feedback import PlayerFeedback
from app.utils.utils import coach_required
from app.utils.permissions import can_manage_account
from app.models.team_organization import TeamOrganization
from app.models.team_settings import TeamSettings
from datetime import date, datetime
from app.utils.team_filter import get_current_team_id
from app.models.season import SeasonRoster
from app.utils.season import (copy_roster, current_season, player_seasons, put_on_roster, roster_entry, roster_rows,
                              team_squads, viewing_season, viewing_squad)
import re
import random

bp = Blueprint('team', __name__, url_prefix='/team')


@bp.route('/')
@login_required
def index():
    """The roster for the season (and squad) being viewed; all time lists
    everyone who has played for the club."""
    form = PlayerFilterForm()
    team_id = get_current_team_id()

    # Get filter parameters
    position = request.args.get('position', '')
    line_preference = request.args.get('line_preference', '')
    gender_match = request.args.get('gender_match', '')
    active_only = 'active_only' in request.args

    # Set form values from query parameters
    if position:
        form.position.data = position
    if line_preference:
        form.line_preference.data = line_preference
    if gender_match:
        form.gender_match.data = gender_match
    form.active_only.data = active_only != 'n'

    roster_season, squad = viewing_season(team_id), viewing_squad(team_id)
    rows = roster_rows(roster_season, squad)
    entries = {}
    query = Player.query.filter_by(team_organization_id=team_id)
    if rows or (roster_season is not None and squad is not None):
        entries = {r.player_id: r for r in rows if r.on_team or not active_only}
        query = query.filter(Player.id.in_(list(entries) or [-1]))
    else:
        if squad is not None:
            query = query.filter(Player.id.in_(db.session.query(SeasonRoster.player_id)
                                               .filter(SeasonRoster.squad_id == squad.id)))
        if active_only:
            query = query.filter(Player.active == True)

    if position:
        query = query.filter(Player.position == position)
    if line_preference:
        query = query.filter(Player.line_preference == line_preference)
    if gender_match:
        query = query.filter(Player.gender_match == gender_match)

    # Sort by this season's shirt number, then name
    def shirt(player):
        entry = entries.get(player.id)
        number = entry.jersey_number if entry and entry.jersey_number is not None else player.jersey_number
        try:
            return (0, int(number), player.name)
        except (TypeError, ValueError):
            return (1, 0, player.name)
    players = sorted(query.all(), key=shirt)

    # Create a form instance for CSRF token
    csrf_form = FlaskForm()

    return render_template('team/index.html',
                         players=players,
                         entries=entries,
                         roster_season=roster_season if (rows or squad is not None) else None,
                         edit_season=roster_season,
                         squads=team_squads(team_id),
                         statuses=SeasonRoster.STATUSES,
                         form=form,
                         csrf_form=csrf_form)


# ── Editing the roster in place ────────────────────────────────────────────

ROSTER_FIELDS = {
    # Saved on the season's roster row
    'jersey': 'season', 'position': 'season', 'squad': 'season', 'status': 'season',
    # Saved on the player
    'line_preference': 'player', 'gender_match': 'player',
}
CHOICES = {
    'position': {'', 'handler', 'cutter', 'hybrid'},
    'line_preference': {'', 'O-line', 'D-line', 'both'},
    'gender_match': {'', 'male', 'female', 'other'},
    'status': {value for value, _ in SeasonRoster.STATUSES},
}


@bp.route('/roster/<int:player_id>', methods=['POST'])
@login_required
@coach_required
def update_roster_field(player_id):
    """Save one roster cell (JSON {field, value, season_id})."""
    from app.models.season import Season

    team_id = get_current_team_id()
    player = Player.query.filter_by(id=player_id, team_organization_id=team_id).first_or_404()
    data = request.get_json(silent=True) or {}
    field, value = data.get('field'), str(data.get('value') if data.get('value') is not None else '').strip()
    if field not in ROSTER_FIELDS:
        return jsonify({'success': False, 'message': 'Unknown field'}), 400
    if field in CHOICES and value not in CHOICES[field]:
        return jsonify({'success': False, 'message': 'Not one of the choices'}), 400

    if ROSTER_FIELDS[field] == 'player':
        setattr(player, field, value or None)
        if field == 'gender_match':
            player.gender = value or None
    else:
        season = Season.query.filter_by(id=data.get('season_id'), team_organization_id=team_id).first()
        if season is None:
            return jsonify({'success': False, 'message': 'Pick a season first'}), 400
        current = current_season(team_id)
        if current is not None and season.start_date > current.start_date:
            # Planning ahead: start from this season's roster, or the one
            # player edited would be the whole of the next season's
            copy_roster(season)
        row = roster_entry(player, season) or put_on_roster(player, season, None, player.jersey_number,
                                                            player.position)
        if field == 'jersey':
            if value and not value.isdigit():
                return jsonify({'success': False, 'message': 'Shirt numbers are whole numbers'}), 400
            row.jersey_number = int(value) if value else None
        elif field == 'position':
            row.position = value or None
        elif field == 'squad':
            row.squad_id = next((s.id for s in team_squads(team_id) if str(s.id) == value), None)
        elif field == 'status':
            if value == 'left' and row.status != 'left':
                row.left_date = date.today() if season.is_current else season.end_date
            elif value != 'left':
                row.left_date = None
            row.status = value
        if season.is_current:
            # The current season's details are also the player's own
            if field == 'jersey':
                player.jersey_number = row.jersey_number
            elif field == 'position':
                player.position = row.position
            elif field == 'status':
                player.active = row.status != 'left'
    db.session.commit()
    return jsonify({'success': True})


_QUICK_LINE = re.compile(r'^#?(\d{1,3})[\s,.\-]+(.+)$')


@bp.route('/quick-add', methods=['POST'])
@login_required
@coach_required
def quick_add():
    """Paste names, one per line (optionally starting with a shirt number);
    each goes on the current season's roster. Existing players with the same
    name are put back on the roster instead of being added twice."""
    team_id = get_current_team_id()
    season = current_season(team_id)
    squad = viewing_squad(team_id)
    existing = {p.name.strip().lower(): p for p in Player.query.filter_by(team_organization_id=team_id)}
    added, returned = [], []
    for line in (request.form.get('names') or '').splitlines():
        line = ' '.join(line.split())
        if not line:
            continue
        m = _QUICK_LINE.match(line)
        number, name = (int(m.group(1)), m.group(2).strip()) if m else (None, line)
        name = name[:100]
        player = existing.get(name.lower())
        if player is None:
            player = Player(name=name, jersey_number=number, active=True, team_organization_id=team_id)
            db.session.add(player)
            existing[name.lower()] = player
            added.append(name)
        else:
            returned.append(name)
        if season is not None:
            entry = roster_entry(player, season)
            put_on_roster(player, season, squad.id if squad else (entry.squad_id if entry else None),
                          number if number is not None else (entry.jersey_number if entry else player.jersey_number),
                          entry.position if entry else player.position)
    db.session.commit()
    parts = []
    if added:
        parts.append(f'{len(added)} player{"s" if len(added) != 1 else ""} added')
    if returned:
        parts.append(f'{len(returned)} already on the club list put on the roster')
    flash(('. '.join(parts) + '.') if parts else 'Paste at least one name.', 'success' if parts else 'warning')
    return redirect(url_for('team.index'))


def _squad_choices(form, team_id):
    form.squad_id.choices = [('', 'No squad')] + [(str(s.id), s.name) for s in team_squads(team_id)]


def _picked_squad(form, team_id):
    return next((s.id for s in team_squads(team_id) if str(s.id) == (form.squad_id.data or '')), None)


@bp.route('/add_player', methods=['GET', 'POST'])
@login_required
@coach_required
def add_player():
    form = PlayerForm()
    _squad_choices(form, get_current_team_id())
    if form.validate_on_submit():
        try:
            
            # Create the player
            player = Player(
                name=form.name.data,
                jersey_number=form.jersey_number.data,
                position=form.position.data,
                gender=form.gender_match.data,
                gender_match=form.gender_match.data,
                line_preference=form.line_preference.data or None,
                email=form.email.data,
                active=form.active.data,
                team_organization_id=get_current_team_id()  # Add team organization ID
            )
            
            db.session.add(player)

            # On this season's roster, unless "on the roster" is unticked
            season = current_season(get_current_team_id())
            if season is not None and form.active.data:
                put_on_roster(player, season, _picked_squad(form, get_current_team_id()),
                              form.jersey_number.data, form.position.data)

            # Create user account if requested
            if form.create_account.data and form.username.data and form.password.data:
                # Check if username already exists
                existing_user = User.query.filter_by(username=form.username.data).first()
                if existing_user:
                    flash(f'Username {form.username.data} is already taken.', 'danger')
                    return render_template('team/player_form.html', title='Add Player', form=form)
                if form.email.data and User.query.filter_by(email=form.email.data).first():
                    flash('That email already has an account (maybe on another team). Save the player without an account, then send them an invite link from the roster: they log in and this team is added to their account.', 'danger')
                    return render_template('team/player_form.html', title='Add Player', form=form)
                
                
                user = User(
                    username=form.username.data,
                    email=form.email.data,
                    role='player',
                    is_superadmin=False,
                    team_organization_id=get_current_team_id()  # Add team organization ID
                )
                user.set_password(form.password.data)
                db.session.add(user)
                db.session.flush()  # Get user.id
                
                # Link player to user
                player.user_id = user.id
            
            db.session.commit()
            flash(f'Player {player.name} has been added!', 'success')
            
            # Check if "Save and Add Another" was clicked
            if 'add_another' in request.form:
                return redirect(url_for('team.add_player'))
            return redirect(url_for('team.index'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding player: {str(e)}', 'danger')
            return render_template('team/player_form.html', title='Add Player', form=form)
            
    return render_template('team/player_form.html', title='Add Player', form=form)

@bp.route('/edit_player/<int:player_id>', methods=['GET', 'POST'])
@login_required
@coach_required
def edit_player(player_id):
    player = Player.query.filter_by(
        id=player_id,
        team_organization_id=get_current_team_id()
    ).first_or_404()
    
    form = PlayerForm(obj=player)
    _squad_choices(form, get_current_team_id())
    season = current_season(get_current_team_id())
    entry = roster_entry(player, season)

    if request.method == 'GET' and player.user_account:
        form.create_account.data = True
        form.username.data = player.user_account.username
    if request.method == 'GET' and entry and entry.squad_id:
        form.squad_id.data = str(entry.squad_id)

    if form.validate_on_submit():
        try:
            player.name = form.name.data
            if player.jersey_number != form.jersey_number.data:
                player.number_provisional = False  # a coach chose it
            player.jersey_number = form.jersey_number.data
            player.position = form.position.data
            player.gender = form.gender_match.data
            player.gender_match = form.gender_match.data
            player.email = form.email.data
            player.line_preference = form.line_preference.data or None
            player.active = form.active.data
            # The current season's roster follows "on the roster"
            if season is not None and (entry is not None or form.active.data):
                put_on_roster(player, season, _picked_squad(form, get_current_team_id()),
                              form.jersey_number.data, form.position.data, on_team=form.active.data)

            # Handle user account
            if form.create_account.data:
                if player.user_account and not can_manage_account(player.user_account):
                    # Their login is shared with another team (or outranks
                    # yours): leave it alone
                    if (form.username.data != player.user_account.username) or form.password.data:
                        flash('Their login wasn\'t changed: only they, or someone who runs every team '
                              'they\'re on, can change it.', 'warning')
                elif player.user_account:
                    # Update existing user account
                    if form.username.data != player.user_account.username:
                        # Check if new username is already taken
                        existing_user = User.query.filter(
                            User.username == form.username.data,
                            User.id != player.user_account.id
                        ).first()
                        
                        if existing_user:
                            flash(f'Username {form.username.data} is already taken.', 'danger')
                            return render_template('team/player_form.html', title='Edit Player', form=form, player=player)
                        
                        player.user_account.username = form.username.data
                    
                    if form.password.data:
                        player.user_account.set_password(form.password.data)
                else:
                    # Check if username is already taken
                    existing_user = User.query.filter_by(username=form.username.data).first()
                    if existing_user:
                        flash(f'Username {form.username.data} is already taken.', 'danger')
                        return render_template('team/player_form.html', title='Edit Player', form=form, player=player)
                    if form.email.data and User.query.filter_by(email=form.email.data).first():
                        flash('That email already has an account (maybe on another team). Save the player without an account, then send them an invite link from the roster: they log in and this team is added to their account.', 'danger')
                        return render_template('team/player_form.html', title='Edit Player', form=form, player=player)
                    
                    
                    # Create new user account
                    user = User(
                        username=form.username.data,
                        email=form.email.data,
                        role='player',
                        is_superadmin=False,
                        team_organization_id=get_current_team_id()  # Add team organization ID
                    )
                    user.set_password(form.password.data)
                    db.session.add(user)
                    db.session.flush()
                    player.user_id = user.id
            
            db.session.commit()
            flash(f'Player {player.name} has been updated!', 'success')
            return redirect(url_for('team.index'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating player: {str(e)}', 'danger')
    
    return render_template('team/player_form.html', title='Edit Player', form=form, player=player)

@bp.route('/delete_player/<int:player_id>', methods=['POST'])
@login_required
@coach_required
def delete_player(player_id):
    try:
        player = Player.query.filter_by(
            id=player_id,
            team_organization_id=get_current_team_id()
        ).first_or_404()
        
        name = player.name

        # Requests to be linked to this profile go with it
        from app.models.link_request import PlayerLinkRequest
        PlayerLinkRequest.query.filter_by(player_id=player_id).delete()

        # Delete player_point_stats
        db.session.execute(
            text("DELETE FROM player_point_stats WHERE player_id = :player_id AND team_organization_id = :team_id"),
            {"player_id": player_id, "team_id": get_current_team_id()}
        )


        # Delete related records - Updated to use new relationship pattern
        # Remove player from clips (many-to-many relationship)
        player.clips = []  # This will remove the associations without deleting clips
        
        LineUp.query.filter_by(
            player_id=player_id,
            team_organization_id=get_current_team_id()
        ).delete()
        
        # Their plays stay, as an unknown player of ours: the points they
        # played keep their goals, passes and turnovers for the team and
        # their teammates. The throws are rebuilt without them.
        Event.query.filter_by(
            receiver_id=player_id,
            team_organization_id=get_current_team_id()
        ).update({Event.receiver_id: None})
        their_points = [point_id for (point_id,) in db.session.query(Event.point_id).filter_by(
            player_id=player_id, team_organization_id=get_current_team_id()).distinct()]
        Event.query.filter_by(
            player_id=player_id,
            team_organization_id=get_current_team_id()
        ).update({Event.player_id: None, Event.is_unknown_player: True})
        Throw.query.filter(Throw.thrower_id == player_id).update({Throw.thrower_id: None})
        Throw.query.filter(Throw.receiver_id == player_id).update({Throw.receiver_id: None})
        rebuild_throws(Point.query.filter(Point.id.in_(their_points)).all() if their_points else [])
        
        Pull.query.filter_by(
            player_id=player_id,
            team_organization_id=get_current_team_id()
        ).delete()

        # Scouting matchups they were down for go back to nobody
        OpponentPlayer.query.filter_by(matched_player_id=player_id).update({OpponentPlayer.matched_player_id: None})
        
        Attendance.query.filter_by(
            player_id=player_id,
            team_organization_id=get_current_team_id()
        ).delete()
        
        if hasattr(player, 'session_rsvps'):
            SessionRSVP.query.filter_by(
                player_id=player_id,
                team_organization_id=get_current_team_id()
            ).delete()

        # Delete associated user account if it exists
        if player.user_account and player.user_account.team_organization_id == get_current_team_id():
            db.session.delete(player.user_account)

        # Finally delete the player
        db.session.delete(player)
        db.session.commit()
        
        flash(f'Player {name} has been deleted successfully.', 'success')
        return redirect(url_for('team.index'))

    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting player: {str(e)}', 'danger')
        return redirect(url_for('team.index'))

@bp.route('/player/<int:player_id>')
@login_required
def player_detail(player_id):
    from sqlalchemy import func, desc
    
    player = Player.query.filter_by(
        id=player_id,
        team_organization_id=get_current_team_id()
    ).first_or_404()
    
    # Get recent lineups
    recent_lineups = player.lineups.filter_by(
        team_organization_id=get_current_team_id()
    ).order_by(desc('id')).limit(10).all()
    
    # Create a list of unique games from these lineups
    unique_games = {}
    recent_games = []
    for lineup in recent_lineups:
        if lineup.point and lineup.point.game:
            game_id = lineup.point.game.id
            if game_id not in unique_games:
                unique_games[game_id] = 1
                recent_games.append(lineup.point.game)
    
    # Calculate games played
    subquery = db.session.query(
        LineUp.point_id
    ).join(
        LineUp.point
    ).filter(
        LineUp.player_id == player_id,
        LineUp.team_organization_id == get_current_team_id()
    ).distinct().subquery()
    
    games_played = db.session.query(func.count()).select_from(subquery).scalar() or 0
    points_played = player.lineups.filter_by(
        team_organization_id=get_current_team_id()
    ).count()
    
    # Pass current date for filtering upcoming sessions
    now = datetime.now().date()

    # Coaches see every note; the player sees the ones shared with them
    feedback = PlayerFeedback.query.filter_by(player_id=player.id)
    if not current_user.is_coach:
        feedback = feedback.filter_by(shared=True)
    recent_feedback = feedback.order_by(PlayerFeedback.created_at.desc()).limit(5).all()

    # Roles this season, what they'd like, and earlier seasons' roles
    from app.routes.roles import roles_season
    from app.utils import roles as team_roles_util
    role_season = roles_season(player.team_organization_id)
    role_roster = roster_entry(player, role_season)
    role_history = [(row.season, [r.role.name for r in team_roles_util.player_roles(row)])
                    for row in sorted(player.season_entries, key=lambda r: r.season.start_date, reverse=True)
                    if row.season_id != (role_season.id if role_season else None) and row.roles]
    role_history = [(season, names) for season, names in role_history if names]
    # The plays their roles are in (playbook switched on)
    role_plays = []
    settings = TeamSettings.query.filter_by(team_id=player.team_organization_id).first()
    if settings is None or settings.playbook_enabled:
        by_role = team_roles_util.plays_by_role(player.team_organization_id)
        role_plays = [(r.role, by_role[r.role_id]) for r in team_roles_util.player_roles(role_roster)
                      if by_role.get(r.role_id)]

    return render_template(
        'team/player_detail.html',
        player=player,
        season_rows=player_seasons(player),
        now=now,
        games_played=games_played,
        points_played=points_played,
        recent_games=recent_games,
        recent_feedback=recent_feedback,
        feedback_tags=PlayerFeedback.CONTEXT_TAGS,
        role_season=role_season,
        on_role_roster=role_roster is not None,
        my_roles=team_roles_util.player_roles(role_roster),
        wanted_roles=team_roles_util.player_roles(role_roster, 'preferred'),
        team_roles=team_roles_util.team_roles(player.team_organization_id),
        role_history=role_history,
        role_plays=role_plays,
        focus=current_focus(player.id),
        **development_for(player),
    )



def development_for(player):
    """Goals and reviews for the profile's Development tab (the player and
    coaches only; nothing for anyone else)."""
    from app.models.feedback import PlayerGoal
    from app.utils import feedback as fbu
    if not (current_user.is_coach or current_user.is_admin or current_user.owns_player(player)):
        return {'goals_active': [], 'goals_done': [], 'reviews': [], 'goal_horizons': PlayerGoal.HORIZONS,
                'check_ins': []}
    from app.utils.self_assessment import player_check_ins
    active, done = fbu.player_goals(player.id)
    return {'goals_active': active, 'goals_done': done, 'goal_horizons': PlayerGoal.HORIZONS,
            'check_ins': player_check_ins(player.id, limit=6),
            'reviews': fbu.player_reviews(player.id, shared_only=not current_user.is_coach)}


def current_focus(player_id):
    from app.utils.feedback import current_focus as focus_now
    return focus_now(player_id)


@bp.route('/player/<int:player_id>/update_goals', methods=['POST'])
@login_required
def update_player_goals(player_id):
    player = Player.query.filter_by(
        id=player_id,
        team_organization_id=get_current_team_id()
    ).first_or_404()
    
    # Check permissions - only the player, coaches, or admins can update goals
    if not (current_user.is_admin or current_user.id == player.user_id or 
            (hasattr(current_user, 'role') and current_user.role == 'coach')):
        flash('You do not have permission to update goals for this player.', 'danger')
        return redirect(url_for('team.player_detail', player_id=player_id, _anchor='development'))
    
    # The old boxes of goals: each line becomes a goal (goals are separate
    # items now, added and changed on the profile's Development tab)
    from app.utils.feedback import goals_from_text
    made = []
    for field, horizon in (('short_term_goals', 'short'), ('mid_term_goals', 'mid'),
                           ('long_term_goals', 'long'), ('skills_to_develop', 'skill')):
        made += goals_from_text(player, request.form.get(field), horizon, current_user.id)
    db.session.commit()
    flash(f'{len(made)} goal{"s" if len(made) != 1 else ""} added.' if made else 'Nothing to add.', 'success')

    return redirect(url_for('team.player_detail', player_id=player_id, _anchor='development'))

@bp.route('/settings/features', methods=['GET', 'POST'])
@login_required
@coach_required
def feature_settings():
    team_id = get_current_team_id()
    team = TeamOrganization.query.get_or_404(team_id)

    # Ensure settings row exists
    if team.settings is None:
        team.settings = TeamSettings(team_id=team.id)
        db.session.add(team.settings)
        db.session.commit()

    settings = team.settings

    if request.method == 'POST':
        from app.help_guide import FLAGS
        for flag in FLAGS:
            setattr(settings, flag, bool(request.form.get(flag)))
        settings.selection_stats_enabled = bool(request.form.get('selection_stats_enabled'))

        db.session.commit()
        flash('Feature visibility updated.', 'success')
        return redirect(url_for('team.feature_settings'))

    from app import help_guide
    return render_template('team/feature_settings.html', team=team,
                           groups=help_guide.FEATURE_GROUPS, labels=help_guide.FLAG_LABELS,
                           features=help_guide.BY_FLAG, presets=help_guide.PRESETS)


def _keeps_account_without(team_id):
    """Is the current user on another team too (so deleting this team
    leaves their account)?"""
    return any(m.team_organization_id != team_id for m in current_user.memberships)


def _own_team_or_403():
    """The team a team admin (captain or admin) runs; superadmins can act on
    the team they've switched to."""
    if not current_user.is_admin:
        abort(403)
    return TeamOrganization.query.get_or_404(get_current_team_id())


@bp.route('/settings/data')
@login_required
def data_settings():
    """Download all the team's data, or delete the team."""
    team = _own_team_or_403()
    from app.utils.team_data import team_tables
    counts = {name: len(rows) for name, rows in team_tables(team.id).items()}
    from app.utils.backup_sheets import BOOKS
    from app.utils.team_data import members_only_here
    only_here = members_only_here(team.id)
    shared = TeamMembership.query.filter_by(team_organization_id=team.id).count() - len(only_here)
    return render_template('team/data_settings.html', team=team, counts=counts, books=BOOKS,
                           members=len(only_here), shared_members=shared,
                           keeps_own_account=_keeps_account_without(team.id))


@bp.route('/settings/data/export')
@login_required
def export_team_data():
    import io
    from slugify import slugify
    from app.utils.team_data import team_export_zip
    team = _own_team_or_403()
    data = team_export_zip(team, current_user)
    current_app.logger.info(f'Team data export: team {team.id} by user {current_user.id}')
    return send_file(io.BytesIO(data), mimetype='application/zip', as_attachment=True,
                     download_name=f'{slugify(team.name)}-data-{datetime.utcnow():%Y-%m-%d}.zip')


@bp.route('/settings/data/spreadsheets')
@bp.route('/settings/data/spreadsheets/<key>')
@login_required
def backup_spreadsheets(key=None):
    """Working spreadsheets to carry on from if the site is down: all of
    them in a zip, or one."""
    from slugify import slugify
    from app.utils.backup_sheets import BOOKS, one_spreadsheet, spreadsheets_zip
    team = _own_team_or_403()
    if key and key not in {k for k, _, _, _ in BOOKS}:
        abort(404)
    if key:
        name, data = one_spreadsheet(team, key)
        kind, end = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 'xlsx'
    else:
        name, data, kind, end = 'spreadsheets', spreadsheets_zip(team), 'application/zip', 'zip'
    current_app.logger.info(f'Spreadsheets download ({key or "all"}): team {team.id} by user {current_user.id}')
    return send_file(data, mimetype=kind, as_attachment=True,
                     download_name=f'{slugify(team.name)}-{slugify(name)}-{datetime.utcnow():%Y-%m-%d}.{end}')


@bp.route('/settings/data/delete', methods=['POST'])
@login_required
def delete_team():
    """Permanently delete the team: every player, game, session and member
    account. Needs the team's name typed out and the admin's password."""
    from app.utils.email import send_email
    from app.utils.team_data import delete_team_data
    team = _own_team_or_403()
    if request.form.get('confirm_name', '').strip() != team.name:
        flash(f'Type the team name exactly ("{team.name}") to delete it.', 'danger')
        return redirect(url_for('team.data_settings'))
    if not current_user.check_password(request.form.get('password', '')):
        flash('Your password was incorrect.', 'danger')
        return redirect(url_for('team.data_settings'))

    team_id, team_name, who = team.id, team.name, current_user.username
    superadmin = current_user.is_superadmin
    keeps_account = _keeps_account_without(team_id)
    deleted = delete_team_data(team_id)
    db.session.commit()
    current_app.logger.warning(f'Team {team_id} "{team_name}" deleted by {who}: {deleted}')
    for admin_email in current_app.config.get('ADMINS', []):
        send_email(admin_email, f'Team deleted on Ultimate Coach: {team_name}',
                   f'{who} deleted the team "{team_name}" and all its data.\n')
    if superadmin or keeps_account:
        from flask import session
        session.pop('current_team_id', None)
        flash(f'"{team_name}" and all its data have been deleted.', 'success')
        return redirect(url_for('team_organization.index') if superadmin else url_for('main.index'))
    logout_user()  # their account went with the team
    flash(f'"{team_name}" and all its data, including your account, have been deleted.', 'success')
    return redirect(url_for('main.index'))


@bp.route('/settings/colours', methods=['GET', 'POST'])
@login_required
@coach_required
def colour_settings():
    """Team colours: two colours the whole site's theme is built from."""
    from app.utils import theme

    team_id = get_current_team_id()
    team = TeamOrganization.query.get_or_404(team_id)
    if team.settings is None:
        team.settings = TeamSettings(team_id=team.id)
        db.session.add(team.settings)
        db.session.commit()
    settings = team.settings

    if request.method == 'POST':
        if request.form.get('action') == 'reset':
            settings.primary_color = None
            settings.accent_color = None
            settings.show_kit_stripe = True
            db.session.commit()
            flash('Colours reset to the Ultimate Coach defaults.', 'success')
            return redirect(url_for('team.colour_settings'))

        primary = theme.normalize_hex(request.form.get('primary_color'))
        accent = theme.normalize_hex(request.form.get('accent_color'))
        if not primary or not accent:
            flash('Pick both colours as hex codes, like #6E1F2F.', 'danger')
            return redirect(url_for('team.colour_settings'))
        settings.primary_color = primary
        settings.accent_color = accent
        settings.show_kit_stripe = bool(request.form.get('show_kit_stripe'))
        db.session.commit()
        flash('Team colours saved.', 'success')
        return redirect(url_for('team.colour_settings'))

    palette = theme.team_palette(settings)
    return render_template('team/colour_settings.html', team=team, palette=palette,
                           presets=theme.PRESETS,
                           contrast=round(theme.contrast_ratio(palette['primary'], palette['on_primary']), 1))


# ─────────────────────────────────────────────────────────
# Bulk Player Import
# ─────────────────────────────────────────────────────────

VALID_POSITIONS    = {'handler', 'cutter', 'hybrid'}
VALID_GENDER_MATCH = {'Mixed', "Women's", "Men's"}

def _generate_username(name, team_id):
    """Derive a unique username from a player's name."""
    parts = name.strip().split()
    base = (parts[0] + (parts[-1][0] if len(parts) > 1 else '')).lower()
    base = re.sub(r'[^a-z0-9]', '', base) or 'player'
    username = base
    counter = 1
    while User.query.filter_by(username=username).first():
        username = f"{base}{counter}"
        counter += 1
    return username


def _temp_password(length=10):
    """Generate a readable temporary password (no ambiguous chars)."""
    chars = 'abcdefghjkmnpqrstuvwxyz23456789'
    return ''.join(random.choices(chars, k=length))


@bp.route('/bulk-import', methods=['GET', 'POST'])
@coach_required
def bulk_import():
    """Paste or upload a CSV of players; optionally auto-create user accounts.

    CSV columns (header row optional):
        name, jersey_number, position, email, gender_match, line_preference
    Only 'name' is required; all other columns are optional.
    """
    team_id = get_current_team_id()

    if request.method == 'POST':
        raw = request.form.get('csv_data', '').strip()
        create_accounts = 'create_accounts' in request.form

        if not raw:
            flash('No data provided — please paste your CSV above.', 'warning')
            return redirect(url_for('team.bulk_import'))

        lines = [l.strip() for l in raw.splitlines() if l.strip()]

        # Skip header row if present
        if lines and lines[0].lower().lstrip('\ufeff').startswith('name'):
            lines = lines[1:]

        results = []   # dicts with keys: name, status, note, credentials
        errors  = []

        for line_no, line in enumerate(lines, 1):
            # Support comma or tab separated
            parts = [p.strip().strip('"') for p in re.split(r'[,\t]', line)]
            name = parts[0] if parts else ''
            if not name:
                errors.append(f"Row {line_no}: empty name, skipped.")
                continue

            # Parse optional fields with sensible defaults/validation
            try:
                jersey = int(parts[1]) if len(parts) > 1 and parts[1] else None
            except ValueError:
                jersey = None

            position = parts[2].lower() if len(parts) > 2 and parts[2].lower() in VALID_POSITIONS else None
            email    = parts[3] if len(parts) > 3 and parts[3] else None
            gm_raw   = parts[4] if len(parts) > 4 else ''
            gender_match = gm_raw if gm_raw in VALID_GENDER_MATCH else 'Mixed'

            # Check for duplicate name within team
            existing = Player.query.filter_by(name=name, team_organization_id=team_id).first()
            if existing:
                errors.append(f"Row {line_no}: '{name}' already exists in roster, skipped.")
                continue

            try:
                player = Player(
                    name=name,
                    jersey_number=jersey,
                    position=position,
                    email=email,
                    gender_match=gender_match,
                    active=True,
                    team_organization_id=team_id,
                )
                db.session.add(player)
                db.session.flush()   # get player.id before creating user

                credentials = None
                if create_accounts:
                    if not email:
                        note = 'No email — account not created'
                    elif User.query.filter_by(email=email).first():
                        note = 'Email already has an account (maybe on another team): send them an invite link'
                    else:
                        username = _generate_username(name, team_id)
                        temp_pw  = _temp_password()
                        user = User(
                            username=username,
                            email=email,
                            role='player',
                            is_superadmin=False,
                            team_organization_id=team_id,
                        )
                        user.set_password(temp_pw)
                        db.session.add(user)
                        db.session.flush()
                        player.user_id = user.id
                        credentials = {'username': username, 'password': temp_pw}
                        note = 'Player + account created'
                else:
                    note = 'Player created'

                db.session.commit()
                results.append({
                    'name': name,
                    'jersey': jersey,
                    'email': email or '—',
                    'note': note,
                    'credentials': credentials,
                })

            except Exception as e:
                db.session.rollback()
                errors.append(f"Row {line_no} ('{name}'): {e}")

        return render_template(
            'team/bulk_import_results.html',
            results=results,
            errors=errors,
            create_accounts=create_accounts,
        )

    return render_template('team/bulk_import.html')


# ── Shirt numbers ──────────────────────────────────────────────────────────

@bp.route('/numbers')
@login_required
def numbers():
    """The club's numbers, 0-99: who wears each (provisional picks marked)
    and which are free. Coaches confirm new players' picks here."""
    from app.utils import numbers as shirt
    team_id = get_current_team_id()
    held, held_back = shirt.holders(team_id), shirt.reserved(team_id)
    return render_template('team/numbers.html', title='Shirt numbers', numbers=shirt.NUMBERS, held=held,
                           reserved=held_back,
                           provisional=shirt.provisional(team_id) if current_user.is_coach else [],
                           free_count=sum(1 for n in shirt.NUMBERS if n not in held and n not in held_back))


@bp.route('/numbers/<int:player_id>/confirm', methods=['POST'])
@login_required
@coach_required
def confirm_number(player_id):
    player = Player.query.filter_by(id=player_id, team_organization_id=get_current_team_id()).first_or_404()
    player.number_provisional = False
    db.session.commit()
    flash(f'#{player.jersey_number} confirmed for {player.name}.', 'success')
    return redirect(url_for('team.numbers'))


@bp.route('/numbers/edit', methods=['GET', 'POST'])
@login_required
@coach_required
def edit_numbers():
    """Every active player's number on one page, for entering the squad's
    record. A clash (or a reserved number) saves nothing."""
    from app.utils import numbers as shirt
    team_id = get_current_team_id()
    players = (Player.query.filter_by(team_organization_id=team_id, active=True)
               .order_by(Player.name).all())
    held_back = shirt.reserved(team_id)
    values, errors = {}, []
    if request.method == 'POST':
        chosen = {}
        for player in players:
            raw = (request.form.get(f'number_{player.id}') or '').strip()
            values[player.id] = raw
            if f'number_{player.id}' not in request.form:
                chosen[player.id] = player.jersey_number  # not on the form: left as it is
            elif not raw:
                chosen[player.id] = None
            elif not raw.isdigit() or int(raw) not in shirt.NUMBERS:
                errors.append(f'{player.name}: "{raw}" isn\'t a number from 0 to 99.')
            else:
                chosen[player.id] = int(raw)
        by_number = {}
        for player in players:
            n = chosen.get(player.id)
            if n is not None:
                by_number.setdefault(n, []).append(player.name)
        errors += [f'{n} is given to {" and ".join(names)}.' for n, names in sorted(by_number.items())
                   if len(names) > 1]
        errors += [f'{n} is reserved ({held_back[n].note or "no note"}). Release it first.'
                   for n in sorted(by_number) if n in held_back
                   and any(p.jersey_number != n for p in players if chosen.get(p.id) == n)]
        if not errors:
            changed = 0
            for player in players:
                n = chosen.get(player.id)
                if n != player.jersey_number or (n is not None and player.number_provisional):
                    shirt.set_number(player, n)
                    changed += 1
            db.session.commit()
            flash(f'Numbers saved ({changed} changed).', 'success')
            return redirect(url_for('team.numbers'))
        for e in errors:
            flash(e, 'danger')
    return render_template('team/numbers_edit.html', title='Set shirt numbers', players=players,
                           values=values, reserved=held_back), (400 if errors else 200)


@bp.route('/numbers/reserve', methods=['POST'])
@login_required
@coach_required
def reserve_number():
    from app.models.player import ReservedNumber
    from app.utils import numbers as shirt
    team_id = get_current_team_id()
    raw = (request.form.get('number') or '').strip()
    note = (request.form.get('note') or '').strip()[:200] or None
    if not raw.isdigit() or int(raw) not in shirt.NUMBERS:
        flash('Reserve a number from 0 to 99.', 'danger')
    elif int(raw) in shirt.reserved(team_id):
        flash(f'{raw} is already reserved.', 'warning')
    elif int(raw) in shirt.holders(team_id):
        flash(f'{raw} is worn by {shirt.holders(team_id)[int(raw)].name}.', 'warning')
    else:
        db.session.add(ReservedNumber(team_organization_id=team_id, number=int(raw), note=note,
                                      created_by=current_user.id))
        db.session.commit()
        flash(f'{raw} reserved.', 'success')
    return redirect(url_for('team.numbers', _anchor='reserved'))


@bp.route('/numbers/reserve/<int:reservation_id>/release', methods=['POST'])
@login_required
@coach_required
def release_number(reservation_id):
    from app.models.player import ReservedNumber
    row = ReservedNumber.query.filter_by(id=reservation_id, team_organization_id=get_current_team_id()).first_or_404()
    db.session.delete(row)
    db.session.commit()
    flash(f'{row.number} is free again.', 'success')
    return redirect(url_for('team.numbers', _anchor='reserved'))
