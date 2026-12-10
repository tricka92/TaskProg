from flask import Flask, render_template, session, redirect, url_for, request
from database.db_config import db, get_db_uri, check_db_connection
from functools import wraps
import json

# Импортируем хелперы
from functional.helpers import NAV_ITEMS, login_required
from functional.utils.dates import format_date
from functional.services.task import get_assignee_tasks_grouped
from functional.routes.auth import auth_bp
from functional.routes.project import projects_bp

from functional.services.dashboard import get_dashboard_data

app = Flask(__name__,
            template_folder='visual/templates',
            static_folder='visual/static')

app.secret_key = 'super_secret_key_for_taskprog_2026'
app.config['SQLALCHEMY_DATABASE_URI'] = get_db_uri()
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)
app.add_template_filter(format_date, 'dmy')

app.register_blueprint(auth_bp)
app.register_blueprint(projects_bp)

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

@app.route('/reports')
@login_required
def reports_page():
    return render_template('stub.html', nav_items=NAV_ITEMS, active='reports', title='Отчёты', description='Здесь мы будем генерировать Word, Excel и PDF.')

@app.route('/settings')
@login_required
def settings_page():
    return render_template('stub.html', nav_items=NAV_ITEMS, active='settings', title='Настройки', description='Настройки профиля и языка.')

with app.app_context():
    check_db_connection()

app.run(debug=True)