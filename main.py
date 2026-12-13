from flask import Flask, render_template, session, redirect, url_for, request, flash

from config import AppConfig
from database.db_config import db, get_db_uri, check_db_connection
from database.models import User
from functional.helpers import NAV_ITEMS, login_required
from functional.utils.dates import format_date
from functional.services.task import get_assignee_tasks_grouped
from functional.services.dashboard import get_dashboard_data, get_planner_limits
from functional.validators.setting_validators import validate_and_parse_settings
from functional.routes.auth import auth_bp
from functional.routes.project import projects_bp
from functional.routes.report import reports_bp
from functional.utils.logger import setup_logging, log_audit_event, get_app_logger
from functional.utils.i18n import (
    normalize_lang,
    translate,
    format_locale_date,
    format_locale_number,
)

app = Flask(
    __name__,
    template_folder='visual/templates',
    static_folder='visual/static',
)

app.secret_key = AppConfig.SECRET_KEY
app.config['SQLALCHEMY_DATABASE_URI'] = get_db_uri()
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = AppConfig.SQLALCHEMY_TRACK_MODIFICATIONS

db.init_app(app)
app.add_template_filter(format_date, 'dmy')

app.register_blueprint(auth_bp)
app.register_blueprint(projects_bp)
app.register_blueprint(reports_bp)

logger = get_app_logger('main')


def get_current_lang() -> str:
    default_lang = normalize_lang(AppConfig.DEFAULT_LANGUAGE)
    return normalize_lang(session.get('lang') or default_lang)


@app.route('/set-lang/<lang>')
def set_language(lang: str):
    session['lang'] = normalize_lang(lang)
    target = request.referrer or url_for('index')
    if not target.startswith('/'):
        target = url_for('index')
    return redirect(target)


@app.context_processor
def inject_i18n():
    lang = get_current_lang()
    return {
        'current_lang': lang,
        't': lambda key, **kwargs: translate(key, lang=lang, **kwargs),
        'fmt_date': lambda val: format_locale_date(val, lang=lang),
        'fmt_num': lambda val, decimals=1: format_locale_number(val, lang=lang, decimals=decimals),
    }


@app.route('/')
def index():
    if session.get('user_id'):
        return redirect(url_for('dashboard'))
    return render_template('welcome.html')


@app.route('/dashboard')
@login_required
def dashboard():
    day_offset = request.args.get('d', 0, type=int)
    data = get_dashboard_data(session.get('user_id'), day_offset)
    return render_template('dashboard.html', nav_items=NAV_ITEMS, active='dashboard', **data)


@app.route('/my-tasks')
@login_required
def my_tasks_page():
    active_tasks, done_tasks = get_assignee_tasks_grouped(session.get('user_id'))
    return render_template(
        'my_task.html',
        nav_items=NAV_ITEMS,
        active='my-tasks',
        active_tasks=active_tasks,
        done_tasks=done_tasks,
    )


@app.route('/settings', methods=['GET', 'POST'])
@login_required
def settings_page():
    user_id = session.get('user_id')
    user = db.session.get(User, user_id)
    if not user:
        session.clear()
        return redirect(url_for('auth.login'))

    active_lang = get_current_lang()
    active_hours, active_tasks = get_planner_limits()

    config_info = {
        'max_hours_per_day': active_hours,
        'max_tasks_per_day': active_tasks,
        'default_task_hours': AppConfig.DEFAULT_TASK_HOURS,
        'visible_days': AppConfig.VISIBLE_DAYS,
        'plan_horizon_days': AppConfig.PLAN_HORIZON_DAYS,
        'app_env': AppConfig.APP_ENV,
        'log_level': AppConfig.LOG_LEVEL,
    }

    form_values = {
        'display_name': user.display_name or '',
        'language': normalize_lang(session.get('lang') or user.language or AppConfig.DEFAULT_LANGUAGE),
        'max_hours_per_day': active_hours,
        'max_tasks_per_day': active_tasks,
    }

    if request.method == 'POST':
        cleaned, errors = validate_and_parse_settings(request.form, current_lang=active_lang)
        form_values = {
            'display_name': cleaned['display_name'] or '',
            'language': cleaned['language'],
            'max_hours_per_day': cleaned['max_hours_per_day'],
            'max_tasks_per_day': cleaned['max_tasks_per_day'],
        }

        if errors:
            first_key = next(iter(errors.values()))
            flash(translate(first_key, lang=active_lang), 'error')
            log_audit_event(
                'settings_update',
                user_id=user.id,
                status='ERROR',
                details=','.join(errors.keys()),
            )
            return render_template(
                'settings.html',
                nav_items=NAV_ITEMS,
                active='settings',
                user=user,
                form_values=form_values,
                config_info=config_info,
            )

        user.display_name = cleaned['display_name']
        user.language = cleaned['language']

        try:
            db.session.commit()
            session['lang'] = cleaned['language']
            session['max_hours_per_day'] = cleaned['max_hours_per_day']
            session['max_tasks_per_day'] = cleaned['max_tasks_per_day']

            logger.info(
                "Updated settings for user_id=%s (lang=%s, max_hours=%s, max_tasks=%s)",
                user.id,
                cleaned['language'],
                cleaned['max_hours_per_day'],
                cleaned['max_tasks_per_day'],
            )
            log_audit_event(
                'settings_update',
                user_id=user.id,
                status='OK',
                details=(
                    f"lang={cleaned['language']}, "
                    f"max_hours={cleaned['max_hours_per_day']}, "
                    f"max_tasks={cleaned['max_tasks_per_day']}"
                ),
            )
            flash(translate('settings.saved_ok', lang=cleaned['language']), 'success')
        except Exception as exc:
            db.session.rollback()
            logger.exception("Failed to save settings for user_id=%s", user.id)
            log_audit_event(
                'settings_update',
                user_id=user.id,
                status='ERROR',
                details=str(exc),
            )
            flash(translate('settings.save_error', lang=active_lang), 'error')

        return redirect(url_for('settings_page'))

    return render_template(
        'settings.html',
        nav_items=NAV_ITEMS,
        active='settings',
        user=user,
        form_values=form_values,
        config_info=config_info,
    )


setup_logging(AppConfig.LOG_LEVEL)

with app.app_context():
    check_db_connection()

if __name__ == '__main__':
    app.run(host=AppConfig.HOST, port=AppConfig.PORT, debug=AppConfig.DEBUG)