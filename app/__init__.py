from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_caching import Cache
from config import Config
from flask_wtf.csrf import CSRFProtect, CSRFError
from flask_moment import Moment
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from werkzeug.middleware.proxy_fix import ProxyFix
from markupsafe import Markup, escape
import os
import json
import re
import markdown
import nh3

db = SQLAlchemy()
migrate = Migrate()
login = LoginManager()
login.login_view = 'auth.login'
login.login_message = 'Please log in to access this page.'
csrf = CSRFProtect()
moment = Moment()
cache = Cache()
# Limits are set per route (login, sign-up, password reset); nothing global
limiter = Limiter(key_func=get_remote_address)

# What the markdown and embed filters keep, on top of nh3's safe defaults
MARKDOWN_ATTRIBUTES = {**nh3.ALLOWED_ATTRIBUTES,
                       '*': {'class', 'id', 'title', 'width', 'height', 'align'}}
EMBED_ATTRIBUTES = {
    'iframe': {'src', 'width', 'height', 'style', 'title', 'allow', 'allowfullscreen',
               'frameborder', 'scrolling', 'loading'},
    'div': {'class', 'style'}, 'p': {'class', 'style'}, 'a': {'href', 'title', 'target'},
}

# e.g. /static/vendor/fabric-5.3.0/fabric.min.js
_VERSIONED_VENDOR = re.compile(r'/static/vendor/[^/]+-\d+\.\d+\.\d+/')

# Content-Security-Policy. The enforced part can't break a page: no plugins,
# no <base> hijacking, forms only post here, only this site may frame us.
CSP = "object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'self'"
# The full policy is report-only for now: browsers report what it would block
# to /csp-report (logged as warnings). Once the logs are quiet, merge it into
# CSP above. Images and frames stay open to https: for pasted links and embeds.
CSP_REPORT_ONLY = '; '.join([
    "default-src 'self'",
    "script-src 'self' 'unsafe-inline'",
    "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com",
    "font-src 'self' data: https://fonts.gstatic.com",
    "img-src 'self' data: blob: https:",
    "media-src 'self' blob: https:",
    "frame-src https:",
    "connect-src 'self'",
    "object-src 'none'", "base-uri 'self'", "form-action 'self'", "frame-ancestors 'self'",
    "report-uri /csp-report",
])


def clean_rich_text(html):
    """HTML from a rich-text editor (clip annotation notes), kept to safe
    formatting: no scripts, event handlers or javascript: links."""
    if not html:
        return html
    return nh3.clean(html, attributes=MARKDOWN_ATTRIBUTES)


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    if app.config.get('SENTRY_DSN') and not app.testing:
        import sentry_sdk
        # No names, emails or form contents in error reports
        sentry_sdk.init(dsn=app.config['SENTRY_DSN'], send_default_pii=False,
                        traces_sample_rate=0)

    # `<sess:session_id>` in a route is a team's session number in the URL
    from app.utils.session_urls import SessionRefConverter
    app.url_map.converters['sess'] = SessionRefConverter

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login.init_app(app)
    csrf.init_app(app)
    moment.init_app(app)
    cache.init_app(app)
    limiter.init_app(app)

    # Behind Railway's proxy, take the visitor's IP and https from the
    # X-Forwarded-* headers (for rate limits and links in emails)
    proxies = app.config.get('PROXY_COUNT', 0)
    if proxies:
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=proxies, x_proto=proxies, x_host=proxies)

    # Ensure the SECRET_KEY is set
    if not app.config.get('SECRET_KEY'):
        app.logger.error('SECRET_KEY is not set: using a random key, so logins and '
                         'shared clip links stop working on every restart. Set SECRET_KEY.')
        app.config['SECRET_KEY'] = os.urandom(24)

    # Configure S3: warn if not configured, expose s3_bucket_url in templates
    with app.app_context():
        from app.utils.s3_utils import check_s3_configuration
        if not check_s3_configuration():
            app.logger.warning("S3 storage is not properly configured!")

        @app.context_processor
        def inject_s3_url():
            return {
                's3_bucket_url': f"https://{app.config['AWS_BUCKET_NAME']}.s3.amazonaws.com"
                if app.config.get('AWS_BUCKET_NAME')
                else None
            }

    # Configure static file serving
    app.static_folder = 'static'
    app.static_url_path = '/static'

    # Lets templates link to optional blueprints (e.g. Discord) only when registered
    app.jinja_env.globals['has_endpoint'] = lambda endpoint: endpoint in app.view_functions
    # The How to Use card that explains a page (navbar help link, checklist)
    from app.help_guide import feature_for_endpoint
    app.jinja_env.globals['help_for_endpoint'] = feature_for_endpoint

    def demo_available():
        from app.demo import demo_user
        try:
            return demo_user() is not None
        except Exception:  # e.g. before the migration has run
            db.session.rollback()
            return False
    app.jinja_env.globals['demo_available'] = demo_available

    # Register custom CLI commands
    from commands import register_commands
    register_commands(app)

    # Template filters
    @app.template_filter('initials')
    def initials_filter(name):
        """Convert a name to initials."""
        words = name.split() if name else []
        return ''.join(word[0].upper() for word in words if word)

    @app.template_filter('nl2br')
    def nl2br_filter(s):
        # Escape first: players write some of this text (their goals)
        if s is None:
            return ''
        return Markup('<br>'.join(escape(line) for line in str(s).split('\n')))

    @app.template_filter('tojsonfilter')
    def tojsonfilter(obj):
        return json.dumps(obj)

    @app.template_filter('markdown')
    def markdown_filter(text):
        if text is None:
            return ''
        md_html = markdown.markdown(
            text,
            extensions=[
                'markdown.extensions.fenced_code',
                'markdown.extensions.tables',
                'markdown.extensions.nl2br',
                'markdown.extensions.sane_lists',
                # attr_list: control image size etc. in markdown, e.g.
                # ![diagram](https://...png){: width="300" }
                'markdown.extensions.attr_list'
            ]
        )
        # Markdown passes raw HTML through, so strip scripts, event
        # handlers and javascript: links before it reaches the page
        return Markup(nh3.clean(md_html, attributes=MARKDOWN_ATTRIBUTES))

    @app.template_filter('rich_text')
    def rich_text_filter(html):
        return Markup(clean_rich_text(html) or '')

    @app.template_filter('embed_html')
    def embed_html_filter(html):
        """Pasted embed code (e.g. Ultiplay): keep only https iframes."""
        if not html:
            return ''
        return Markup(nh3.clean(html, tags={'iframe', 'div', 'p', 'a'},
                                attributes=EMBED_ATTRIBUTES, url_schemes={'https'}))

    @app.after_request
    def security_headers(response):
        response.headers.setdefault('X-Content-Type-Options', 'nosniff')
        response.headers.setdefault('Referrer-Policy', 'strict-origin-when-cross-origin')
        # Pages may only be framed by this site (stops clickjacking)
        response.headers.setdefault('X-Frame-Options', 'SAMEORIGIN')
        if app.config.get('SESSION_COOKIE_SECURE'):
            response.headers.setdefault('Strict-Transport-Security', 'max-age=31536000')
        if 'Content-Security-Policy' not in response.headers:  # some routes set their own
            response.headers['Content-Security-Policy'] = CSP
            response.headers['Content-Security-Policy-Report-Only'] = CSP_REPORT_ONLY
        # Libraries in a folder named for their version never change: keep
        # them on the device, so a pitch with no signal can still draw
        if response.status_code == 200 and _VERSIONED_VENDOR.match(request.path):
            response.headers['Cache-Control'] = 'public, max-age=31536000, immutable'
        return response

    # Error handlers
    @app.errorhandler(CSRFError)
    def handle_csrf_error(e):
        from flask import request, render_template
        message = 'This page had expired. Go back, refresh the page and try again.'
        if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest' \
                or request.accept_mimetypes.best == 'application/json':
            return jsonify({'success': False, 'message': message}), 400
        return render_template('error.html', error_message=message), 400

    @app.errorhandler(429)
    def too_many_requests(e):
        from flask import render_template
        return render_template('error.html', error_message=(
            'Too many attempts from your connection. Please wait a few minutes '
            'and try again.')), 429

    @app.errorhandler(413)
    def too_large(e):
        return jsonify({
            'success': False,
            'message': f'File too large. Maximum size is {app.config["MAX_CONTENT_LENGTH"] / (1024 * 1024)}MB'
        }), 413

    # Register blueprints
    from app.routes.main import bp as main_bp
    app.register_blueprint(main_bp)

    from app.routes.calendar_routes import calendar_bp
    app.register_blueprint(calendar_bp)

    from app.routes.auth import bp as auth_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')

    from app.routes.team import bp as team_bp
    app.register_blueprint(team_bp)

    from app.routes.seasons import bp as seasons_bp
    app.register_blueprint(seasons_bp)

    from app.routes.roles import bp as roles_bp
    app.register_blueprint(roles_bp)

    from app.routes.tournament import bp as tournament_bp
    app.register_blueprint(tournament_bp)

    from app.routes.game import bp as game_bp
    app.register_blueprint(game_bp)

    from app.routes.point import bp as point_bp
    app.register_blueprint(point_bp)

    from app.routes.stat import bp as stat_bp
    app.register_blueprint(stat_bp)

    from app.routes.stats import bp as stats_dashboard_bp
    app.register_blueprint(stats_dashboard_bp)

    from app.routes.clip import bp as clip_bp
    app.register_blueprint(clip_bp)

    from app.routes.session import bp as session_bp
    app.register_blueprint(session_bp)

    from app.routes.training import bp as training_bp
    app.register_blueprint(training_bp)

    from app.routes.season_plan import bp as season_plan_bp
    app.register_blueprint(season_plan_bp)
    from app.routes.handbook import bp as handbook_bp
    app.register_blueprint(handbook_bp)
    from app.routes.leadership import bp as leadership_bp
    app.register_blueprint(leadership_bp)
    from app.routes.questions import bp as questions_bp
    app.register_blueprint(questions_bp)

    from app.routes.scouting import bp as scouting_bp
    app.register_blueprint(scouting_bp)

    from app.routes.playbook import bp as playbook_bp
    app.register_blueprint(playbook_bp)

    from app.routes.theory import bp as theory_bp
    app.register_blueprint(theory_bp)

    from app.routes.search import bp as search_bp
    app.register_blueprint(search_bp)

    from app.routes.data_management_routes import bp as data_management_bp
    app.register_blueprint(data_management_bp)

    from app.routes.fitness import bp as fitness_bp
    app.register_blueprint(fitness_bp)

    from app.routes.gameday import bp as gameday_bp
    app.register_blueprint(gameday_bp)

    from app.routes.team_organization import bp as team_organization_bp
    app.register_blueprint(team_organization_bp)

    from app.routes.programmes import bp as programmes_bp
    app.register_blueprint(programmes_bp)

    # Trials: the leaders' pages, and the ones opened with a link or code
    from app.routes.trials import bp as trials_bp
    app.register_blueprint(trials_bp)
    from app.routes.trial_public import bp as trial_public_bp
    app.register_blueprint(trial_public_bp)

    # Player view: coaches see the site as a player does
    from app.routes.player_view import bp as player_view_bp
    app.register_blueprint(player_view_bp)

    # Coach feedback blueprint
    from app.routes.feedback import bp as feedback_bp
    app.register_blueprint(feedback_bp)

    # Player check-ins (self-assessment rubric)
    from app.routes.self_assessment import bp as checkin_bp
    app.register_blueprint(checkin_bp)

    # Getting-started guide
    from app.routes.onboarding import bp as onboarding_bp
    app.register_blueprint(onboarding_bp)

    # Import the models package so ALL models are registered.
    # This ensures all models are loaded into SQLAlchemy's metadata
    from app import models as app_models  # noqa: F401
    # New games, tournaments and sessions are put in a season as they're saved
    from app.utils import season as _season_listeners  # noqa: F401

    # Create upload directory structure
    try:
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        for subdir in ['drills', 'playbook', 'theory', 'temp']:
            os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], subdir), exist_ok=True)
        # Test write permissions
        test_file = os.path.join(app.config['UPLOAD_FOLDER'], 'temp', 'test.txt')
        with open(test_file, 'w') as f:
            f.write('test')
        os.remove(test_file)
    except Exception as e:
        app.logger.error(f"Storage initialization error: {str(e)}")
        raise

    # App context: register context processors
    with app.app_context():
        from app.context_processors import team_info_processor
        app.context_processor(team_info_processor)

        # Only run create_all if explicitly enabled (e.g., local dev).
        # In production and during migrations, rely on Alembic.
        if app.config.get('RUN_CREATE_ALL', False):
            db.create_all()

    # Discord: always available; a team turns it on from its settings, and
    # the site's bot (DISCORD_* variables) gives one-click setup and buttons
    from app.discord.routes import discord_bp
    app.register_blueprint(discord_bp)
    from app.discord.api import bot_ready as discord_ready
    app.jinja_env.globals['discord_ready'] = discord_ready
    from app.discord import events as discord_events
    discord_events.register()

    # Background jobs: training dates, answer reminders, weekly Discord posts
    from app.scheduler import init_scheduler
    init_scheduler(app)

    # ── Guest read-only enforcement ───────────────────────────────
    @app.before_request
    def block_guest_writes():
        """
        Guests (role='guest') may browse the site but cannot mutate any data.
        Any non-GET request from a guest is blocked here, before it reaches a route.
        JSON/AJAX callers receive a 403 JSON response; regular form posts get a
        flash message and a redirect back to where they came from.
        """
        from flask_login import current_user
        from flask import request as req, redirect, url_for, flash, jsonify as _jsonify

        if not current_user.is_authenticated:
            return None
        if not getattr(current_user, 'is_guest', False):
            return None
        # Pages that change something though they're opened with GET: linking
        # a Discord account to the login, making a public link to a session
        if ((req.blueprint == 'discord' and req.endpoint != 'discord.settings')
                or req.endpoint == 'session.generate_share_link'):
            flash('You are viewing in guest/demo mode — changes cannot be saved.', 'warning')
            return redirect(url_for('main.index'))
        if req.method in ('GET', 'HEAD', 'OPTIONS'):
            return None
        # Allow the logout POST (CSRF-protected form submit)
        # (and the browser's own CSP reports, which would otherwise leave a
        # "changes cannot be saved" warning on the next page)
        if req.endpoint in ('auth.logout', 'auth.login', 'auth.demo_login', 'main.csp_report'):
            return None
        # Player view only changes what this login sees, never the team's data
        if req.blueprint == 'player_view':
            return None
        # Trial pages work from the link or code, whoever is logged in
        if req.blueprint == 'trial_public':
            return None

        # AJAX / JSON callers
        is_ajax = (
            req.is_json
            or req.headers.get('X-Requested-With') == 'XMLHttpRequest'
            or 'application/json' in req.headers.get('Accept', '')
        )
        if is_ajax:
            if req.endpoint in ('trials.assess_save', 'trials.scan_save'):
                # 422 says it never will save, so the page doesn't keep trying
                return _jsonify(ok=False, message="Just a demo, so that wasn't saved."), 422
            return _jsonify({'success': False, 'message': 'Guest accounts are read-only.'}), 403

        # Regular form submissions
        flash('You are viewing in guest/demo mode — changes cannot be saved.', 'warning')
        return redirect(req.referrer or url_for('main.index'))

    @app.before_request
    def block_preview_writes():
        """In player view as a roster player (a coach seeing someone else's
        view), nothing is saved: they'd be answering, commenting or setting
        goals as that player. Player view on their own profile isn't
        affected."""
        from flask_login import current_user
        from flask import request as req, redirect, url_for, flash, jsonify as _jsonify

        if req.method in ('GET', 'HEAD', 'OPTIONS'):
            return None
        if not current_user.is_authenticated or not current_user.previewing_other_player:
            return None
        if req.blueprint == 'player_view' or req.endpoint in ('auth.logout', 'auth.login'):
            return None
        message = ('You’re previewing as ' + current_user.player.name +
                   ', so changes aren’t saved. Leave player view to make changes.')
        if (req.is_json or req.headers.get('X-Requested-With') == 'XMLHttpRequest'
                or 'application/json' in req.headers.get('Accept', '')):
            return _jsonify({'success': False, 'message': message}), 403
        flash(message, 'warning')
        return redirect(req.referrer or url_for('main.index'))

    # Register central error handlers last
    from app.error_handlers import register_error_handlers
    register_error_handlers(app)

    return app


# Optional: keep these imports available at module level if elsewhere relies on them
from app.models import User, Player, TeamOrganization  # noqa: E402,F401