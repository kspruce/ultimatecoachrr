from flask import Blueprint, abort, render_template, redirect, request, url_for
from app.utils.team_filter import get_current_team_id
from flask_login import current_user, login_required
from app import csrf, db, limiter, onboarding
import logging
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


bp = Blueprint('main', __name__)


@bp.route('/')
@bp.route('/index')
def index():
    # First visit (or a promotion): show the welcome for their role
    if current_user.is_authenticated and onboarding.needs_welcome(current_user):
        return redirect(url_for('onboarding.welcome'))
    if not current_user.is_authenticated:
        return render_template('index.html', title='Home')

    from app.models.team_organization import TeamOrganization
    from app.utils import dashboard

    team_id = get_current_team_id()
    team = TeamOrganization.query.get(team_id) if team_id else None
    checklist = roster_signup = None
    my_training = []
    if team and not current_user.is_guest:
        checklist = onboarding.progress(current_user, team)
        if checklist and (checklist['dismissed'] or checklist['complete']):
            checklist = None
        if current_user.is_coach:
            roster_signup = onboarding.roster_signup(team.id)
        player = getattr(current_user, 'player', None)
        if player is not None and player.team_organization_id == team.id:
            try:
                from app.utils.programmes import players_week
                my_training = players_week(player)
            except Exception:
                logger.exception('Could not work out this week\'s programme sessions')

    data = {}
    if team:
        try:
            data = dashboard.build(current_user, team.id, team.settings, roster_signup)
        except Exception:
            # A broken panel shouldn't take the home page down with it
            logger.exception('Could not build the dashboard')
            db.session.rollback()

    return render_template('index.html',
                           title='Home',
                           team_name=team.name if team else None,
                           checklist=checklist,
                           my_training=my_training,
                           **data)


@bp.route('/privacy')
def privacy():
    from flask import current_app
    from app.utils.email import email_provider
    config = current_app.config
    return render_template('privacy.html', title='Privacy policy',
                           operator=config.get('SITE_OPERATOR'),
                           contact=config.get('PRIVACY_CONTACT_EMAIL'),
                           backup_days=config.get('BACKUP_RETENTION_DAYS', 30),
                           email_service=email_provider(),
                           sentry=bool(config.get('SENTRY_DSN')),
                           s3=bool(config.get('AWS_BUCKET_NAME')),
                           discord='discord.settings' in current_app.view_functions)


@bp.route('/about')
def about():
    """The public tour: everything the site does, for people deciding whether to use it."""
    from app import help_guide
    return render_template('about.html', title='About', guide=help_guide.guide_for(None, None),
                           roles=onboarding.ROLES)


def _guide_nav():
    """The nav checks for features that only show when there's something in them."""
    from app.routes.handbook import handbook_nav
    from app.routes.leadership import leadership_nav
    from app.routes.programmes import programme_nav
    from app.routes.season_plan import season_plan_nav
    return {**handbook_nav(), **leadership_nav(), **programme_nav(), **season_plan_nav()}


@bp.route('/how-to-use')
def how_to_use():
    """The guide: what the site offers, how to use each part and how to make
    it yours, for this reader's role and the features their team has on."""
    from app import help_guide
    from app.models.team_organization import TeamOrganization

    team = checklist = role = None
    if current_user.is_authenticated:
        team_id = get_current_team_id()
        team = db.session.get(TeamOrganization, team_id) if team_id else None
        role = onboarding.role_info(current_user)
        if team and not current_user.is_guest:
            checklist = onboarding.progress(current_user, team)
    settings = team.settings if team else None
    return render_template('how_to_use.html', title='How to Use Ultimate Coach',
                           guide=help_guide.guide_for(current_user, settings, _guide_nav()),
                           team=team, settings=settings, checklist=checklist, role=role,
                           roles=onboarding.ROLES)

@bp.route('/manifest.webmanifest')
def manifest():
    """Lets phones add the site to the home screen and open it like an app."""
    from flask import jsonify
    icon = lambda name: url_for('static', filename=f'icons/{name}')  # noqa: E731
    response = jsonify({
        'name': 'Ultimate Coach',
        'short_name': 'Ultimate Coach',
        'description': 'Sessions, stats, scouting and selection for ultimate frisbee teams.',
        'start_url': '/',
        'scope': '/',
        'display': 'standalone',
        'background_color': '#FBF8F2',
        'theme_color': '#6E1F2F',
        'icons': [
            {'src': icon('icon-192.png'), 'sizes': '192x192', 'type': 'image/png'},
            {'src': icon('icon-512.png'), 'sizes': '512x512', 'type': 'image/png'},
            {'src': icon('icon-512.png'), 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'},
        ],
        'shortcuts': [
            {'name': 'Record stats', 'url': url_for('gameday.index')},
            {'name': 'Calendar', 'url': url_for('calendar.index')},
            {'name': 'Stats', 'url': url_for('stats_dashboard.index')},
        ],
    })
    response.mimetype = 'application/manifest+json'
    response.headers['Cache-Control'] = 'public, max-age=3600'
    return response


@bp.route('/demo/tour/<stop>')
@login_required
def demo_tour(stop):
    """The "start here" links in the demo banner: each goes to the best
    example of one feature on the team being looked round."""
    from app.demo import DEMO_TOUR_PLAYER, demo_team
    from app.models.game import Game
    from app.models.player import Player
    from app.models.playbook import Play
    from app.models.session import SessionPlan
    from app.utils.team_filter import get_current_team_id
    from datetime import date
    team_id = get_current_team_id()
    target = None
    if stop == 'game':
        game = (Game.query.filter_by(team_organization_id=team_id)
                .filter(Game.our_score + Game.their_score > 0)
                .order_by(Game.date.desc(), Game.id.desc()).first())
        target = url_for('stats_dashboard.game_stats', game_id=game.id) if game else url_for('stats_dashboard.index')
    elif stop == 'player':
        players = Player.query.filter_by(team_organization_id=team_id)
        player = None
        if demo_team() is not None and demo_team().id == team_id:
            # A player whose page shows focus areas, not one with nothing to work on
            player = players.filter_by(name=DEMO_TOUR_PLAYER).first()
        player = player or players.order_by(Player.id).first()
        target = (url_for('stats_dashboard.player_stats', player_id=player.id) if player
                  else url_for('stats_dashboard.index'))
    elif stop == 'session':
        plan = (SessionPlan.query.filter(SessionPlan.team_organization_id == team_id,
                                         SessionPlan.date >= date.today())
                .order_by(SessionPlan.date).first())
        target = url_for('session.detail', session_id=plan.id) if plan else url_for('session.index')
    elif stop == 'play':
        play = Play.query.filter_by(team_organization_id=team_id).order_by(Play.id).first()
        target = url_for('playbook.view_play', play_id=play.id) if play else url_for('playbook.index')
    elif stop == 'trial':
        from app.models.trial import Trial
        from app.utils.trials import trials_on
        trial = Trial.query.filter_by(team_organization_id=team_id).order_by(Trial.id.desc()).first()
        if trial and current_user.is_coach and trials_on(team_id):
            target = url_for('trials.review', trial_id=trial.id)
        else:
            target = url_for('main.index')
    if target is None:
        abort(404)
    return redirect(target)


@bp.route('/admin/data-management')
def data_management():
    """The old backup page: everything now lives on the enhanced page."""
    return redirect(url_for('data_management.data_management'), code=301)


@bp.route('/csp-report', methods=['POST'])
@csrf.exempt
@limiter.limit('30 per minute')
def csp_report():
    """Browsers post here when a page breaks the report-only CSP (see
    CSP_REPORT_ONLY in app/__init__.py)."""
    report = (request.get_json(force=True, silent=True) or {}).get('csp-report') or {}
    logger.warning('CSP would block %s (%s) on %s', str(report.get('blocked-uri'))[:200],
                   str(report.get('violated-directive'))[:80],
                   str(report.get('document-uri'))[:200])
    return '', 204
