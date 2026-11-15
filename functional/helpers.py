from functools import wraps
from flask import session, flash, redirect, url_for, request

# Выносим меню сюда, чтобы оно было доступно везде
NAV_ITEMS = [
    {'key': 'dashboard', 'title': 'Главная', 'url': '/dashboard'},
    {'key': 'projects', 'title': 'Проекты', 'url': '/projects'},
    {'key': 'my-tasks', 'title': 'Мои задачи', 'url': '/my-tasks'},
    {'key': 'reports', 'title': 'Отчёты', 'url': '/reports'},
    {'key': 'settings', 'title': 'Настройки', 'url': '/settings'},
]

# Выносим декоратор сюда
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('user_id'):
            flash('Войдите, чтобы продолжить', 'error')
            return redirect(url_for('auth.login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function