from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from database.db_config import db
from database.models import User

# Создаем Blueprint для авторизации
auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        display_name = request.form.get('display_name', '')
        password = request.form['password']
        password_confirm = request.form['password_confirm']

        # Проверки
        if password != password_confirm:
            flash('Пароли не совпадают', 'error')
            return redirect(url_for('auth.register'))

        if User.query.filter_by(username=username).first():
            flash('Этот никнейм уже занят', 'error')
            return redirect(url_for('auth.register'))

        # Создание пользователя
        new_user = User(
            username=username,
            display_name=display_name if display_name else username,
            password_hash=generate_password_hash(password)
        )
        db.session.add(new_user)
        db.session.commit()

        # Автоматический вход
        session['user_id'] = new_user.id
        session['username'] = new_user.display_name
        return redirect(url_for('dashboard'))

    return render_template('register.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password_hash, password):
            session['user_id'] = user.id
            session['username'] = user.display_name

            # Возврат на страницу, куда хотел попасть
            next_page = request.args.get('next')
            if next_page and next_page.startswith('/'):
                return redirect(next_page)
            return redirect(url_for('dashboard'))
        else:
            flash('Неверный никнейм или пароль', 'error')
            return redirect(url_for('auth.login'))

    return render_template('login.html')


@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))