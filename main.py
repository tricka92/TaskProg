from flask import Flask, render_template, session, redirect, url_for, request
from config import AppConfig
from database.db_config import db, get_db_uri, check_db_connection
from functional.helpers import NAV_ITEMS, login_required
from functional.utils.dates import format_date
from functional.services.task import get_assignee_tasks_grouped
from functional.routes.auth import auth_bp
from functional.routes.project import projects_bp
from functional.routes.report import reports_bp
from functional.services.dashboard import get_dashboard_data
from functional.utils.logger import setup_logging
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


@app.route('/settings')
@login_required
def settings_page():
    lang = get_current_lang()
    title = translate('nav.settings', lang=lang)
    return render_template(
        'stub.html',
        nav_items=NAV_ITEMS,
        active='settings',
        title=title,
        description=title,
    )


setup_logging(AppConfig.LOG_LEVEL)

with app.app_context():
    check_db_connection()

if __name__ == '__main__':
    app.run(host=AppConfig.HOST, port=AppConfig.PORT, debug=AppConfig.DEBUG)