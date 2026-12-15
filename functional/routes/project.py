from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, abort
from database.db_config import db
from functional.validators.project_validator import validate_project_data
from functional.validators.task_validator import validate_task_data
from functional.utils.text_utils import normalize_spaces, is_valid_username
from functional.services.project import (
    create_new_project,
    delete_project_by_id,
    build_project_summaries,
    remove_project_member,
)
from functional.services.task import (
    create_new_task,
    update_task,
    delete_task,
    set_task_status,
    STATUSES,
)
from functional.helpers import login_required, NAV_ITEMS
from database.models import Project, ProjectMember, Task, TaskAssignee, User

projects_bp = Blueprint('projects', __name__)


@projects_bp.route('/projects/new', methods=['GET', 'POST'])
@login_required
def create_project():
    if request.method == 'POST':
        name = normalize_spaces(request.form.get('name', ''))
        description = normalize_spaces(request.form.get('description', ''))
        due_date_str = (request.form.get('due_date') or '').strip()

        errors = validate_project_data(name, description, due_date_str, allow_past_deadline=False)
        if errors:
            flash(list(errors.values())[0], 'error')
            return redirect(url_for('projects.create_project'))

        create_new_project(
            name=name,
            description=description,
            owner_id=session.get('user_id'),
            due_date=due_date_str,
        )

        flash(f'Проект "{name}" успешно создан!', 'success')
        return redirect(url_for('dashboard'))

    return render_template('project_form.html', nav_items=NAV_ITEMS, active='projects')


@projects_bp.route('/projects')
@login_required
def list_projects():
    projects_data = build_project_summaries(session.get('user_id'))
    return render_template('projects_list.html', nav_items=NAV_ITEMS, active='projects', projects=projects_data)


@projects_bp.route('/projects/<int:project_id>')
@login_required
def project_detail(project_id):
    user_id = session.get('user_id')
    project = Project.query.get_or_404(project_id)

    is_member = ProjectMember.query.filter_by(project_id=project_id, user_id=user_id).first()
    is_task_assignee = (
        Task.query
        .join(TaskAssignee, TaskAssignee.task_id == Task.id)
        .filter(Task.project_id == project_id, TaskAssignee.user_id == user_id)
        .first()
    )
    if not is_member and not is_task_assignee and project.owner_id != user_id:
        abort(403)

    tasks = Task.query.filter_by(project_id=project_id).all()
    members = ProjectMember.query.filter_by(project_id=project_id).all()

    return render_template(
        'project_detail.html',
        nav_items=NAV_ITEMS,
        active='projects',
        project=project,
        tasks=tasks,
        members=members,
    )


@projects_bp.route('/projects/<int:project_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_project(project_id):
    project = Project.query.get_or_404(project_id)

    if project.owner_id != session.get('user_id'):
        flash('У вас нет прав на редактирование этого проекта.', 'error')
        return redirect(url_for('projects.project_detail', project_id=project.id))

    if request.method == 'POST':
        name = normalize_spaces(request.form.get('name', ''))
        description = normalize_spaces(request.form.get('description', ''))
        color = (request.form.get('color') or project.color_class or 'cat-6').strip()
        due_date_str = (request.form.get('due_date') or '').strip()

        errors = validate_project_data(name, description, due_date_str, allow_past_deadline=True)
        if errors:
            flash(list(errors.values())[0], 'error')
            return redirect(url_for('projects.edit_project', project_id=project.id))

        project.name = name
        project.description = description
        project.color_class = color
        if due_date_str:
            project.deadline = datetime.strptime(due_date_str, '%Y-%m-%d').date()
        else:
            project.deadline = None

        db.session.commit()
        flash('Проект успешно обновлен!', 'success')
        return redirect(url_for('projects.project_detail', project_id=project.id))

    return render_template('project_form.html', nav_items=NAV_ITEMS, active='projects', project=project)


@projects_bp.route('/projects/<int:project_id>/delete', methods=['POST'])
@login_required
def delete_project(project_id):
    project = Project.query.get_or_404(project_id)

    if project.owner_id != session.get('user_id'):
        flash('У вас нет прав на удаление этого проекта.', 'error')
        return redirect(url_for('projects.project_detail', project_id=project.id))

    name = project.name
    delete_project_by_id(project_id)
    flash(f'Проект "{name}" был удален.', 'success')
    return redirect(url_for('projects.list_projects'))


@projects_bp.route('/projects/<int:project_id>/add_member', methods=['POST'])
@login_required
def add_member(project_id):
    project = Project.query.get_or_404(project_id)

    if project.owner_id != session.get('user_id'):
        flash('Только владелец может добавлять участников.', 'error')
        return redirect(url_for('projects.project_detail', project_id=project.id))

    username = normalize_spaces(request.form.get('username', ''))
    if not is_valid_username(username):
        flash('Некорректный формат ника (допустимы латиница, цифры, ., _, -, от 3 до 32 символов).', 'error')
        return redirect(url_for('projects.project_detail', project_id=project.id))

    user_to_add = User.query.filter_by(username=username).first()
    if not user_to_add:
        flash(f'Пользователь с ником "{username}" не найден.', 'error')
        return redirect(url_for('projects.project_detail', project_id=project.id))

    existing = ProjectMember.query.filter_by(project_id=project.id, user_id=user_to_add.id).first()
    if existing:
        flash(f'Пользователь "{username}" уже участвует в проекте.', 'error')
        return redirect(url_for('projects.project_detail', project_id=project.id))

    new_member = ProjectMember(
        project_id=project.id,
        user_id=user_to_add.id,
        role='участник',
    )
    db.session.add(new_member)
    db.session.commit()

    flash(f'Пользователь "{username}" добавлен в проект!', 'success')
    return redirect(url_for('projects.project_detail', project_id=project.id))


@projects_bp.route('/projects/<int:project_id>/tasks/new', methods=['GET', 'POST'])
@login_required
def create_task(project_id):
    project = Project.query.get_or_404(project_id)
    user_id = session.get('user_id')

    if project.owner_id != user_id:
        flash('Только владелец проекта может добавлять задачи.', 'error')
        return redirect(url_for('projects.project_detail', project_id=project.id))

    if request.method == 'POST':
        title = normalize_spaces(request.form.get('title', ''))
        description = normalize_spaces(request.form.get('description', ''))
        status = (request.form.get('status') or 'Новая').strip()
        priority = request.form.get('priority', 2)
        due_date_str = (request.form.get('due_date') or '').strip()
        estimated_hours = request.form.get('estimated_hours')
        assignee_ids = request.form.getlist('assignee_ids')

        errors = validate_task_data(
            title=title,
            description=description,
            status=status,
            priority=priority,
            due_date_str=due_date_str,
            estimated_hours=estimated_hours,
        )
        if errors:
            flash(list(errors.values())[0], 'error')
            return redirect(url_for('projects.create_task', project_id=project.id))

        create_new_task(
            project_id=project.id,
            title=title,
            description=description,
            status=status,
            priority=priority,
            due_date_str=due_date_str,
            estimated_hours=estimated_hours,
            assignee_ids=assignee_ids,
        )

        flash(f'Задача "{title}" успешно добавлена!', 'success')
        return redirect(url_for('projects.project_detail', project_id=project.id))

    members = ProjectMember.query.filter_by(project_id=project.id).all()
    return render_template('task_form.html', nav_items=NAV_ITEMS, active='projects', project=project, members=members)


@projects_bp.route('/tasks/<int:task_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_task(task_id):
    task = Task.query.get_or_404(task_id)
    project = task.project

    if project.owner_id != session.get('user_id'):
        flash('Только владелец проекта может редактировать задачи.', 'error')
        return redirect(url_for('projects.project_detail', project_id=project.id))

    if request.method == 'POST':
        title = normalize_spaces(request.form.get('title', ''))
        description = normalize_spaces(request.form.get('description', ''))
        status = (request.form.get('status') or task.status).strip()
        priority = request.form.get('priority', 2)
        due_date_str = (request.form.get('due_date') or '').strip()
        estimated_hours = request.form.get('estimated_hours')

        errors = validate_task_data(
            title=title,
            description=description,
            status=status,
            priority=priority,
            due_date_str=due_date_str,
            estimated_hours=estimated_hours,
        )
        if errors:
            flash(list(errors.values())[0], 'error')
            return redirect(url_for('projects.edit_task', task_id=task.id))

        update_task(
            task,
            title=title,
            description=description,
            status=status,
            priority=priority,
            due_date_str=due_date_str,
            estimated_hours=estimated_hours,
            assignee_ids=request.form.getlist('assignee_ids'),
        )
        flash('Задача обновлена.', 'success')
        return redirect(url_for('projects.project_detail', project_id=project.id))

    members = ProjectMember.query.filter_by(project_id=project.id).all()
    assigned_ids = {a.user_id for a in task.assignees}
    return render_template(
        'task_form.html',
        nav_items=NAV_ITEMS,
        active='projects',
        project=project,
        members=members,
        task=task,
        assigned_ids=assigned_ids,
    )


@projects_bp.route('/tasks/<int:task_id>/delete', methods=['POST'])
@login_required
def delete_task_route(task_id):
    task = Task.query.get_or_404(task_id)
    project_id = task.project_id

    if task.project.owner_id != session.get('user_id'):
        flash('Только владелец проекта может удалять задачи.', 'error')
        return redirect(url_for('projects.project_detail', project_id=project_id))

    title = task.title
    delete_task(task)
    flash(f'Задача "{title}" удалена.', 'success')
    return redirect(url_for('projects.project_detail', project_id=project_id))


@projects_bp.route('/tasks/<int:task_id>/status', methods=['POST'])
@login_required
def change_task_status(task_id):
    task = Task.query.get_or_404(task_id)
    user_id = session.get('user_id')

    is_owner = task.project.owner_id == user_id
    is_assignee = any(a.user_id == user_id for a in task.assignees)
    if not (is_owner or is_assignee):
        flash('Менять статус может владелец или исполнитель задачи.', 'error')
        return redirect(url_for('projects.project_detail', project_id=task.project_id))

    new_status = (request.form.get('status') or '').strip()
    if new_status not in STATUSES or not set_task_status(task, new_status):
        flash('Недопустимый статус.', 'error')

    next_url = request.form.get('next', '')
    if next_url.startswith('/') and not next_url.startswith('//'):
        return redirect(next_url)
    return redirect(url_for('projects.project_detail', project_id=task.project_id))


@projects_bp.route('/<int:project_id>/members/<int:user_id>/remove', methods=['POST'])
@login_required
def remove_member_route(project_id, user_id):
    ok, msg = remove_project_member(project_id, user_id, session.get('user_id'))
    flash(msg, 'success' if ok else 'error')
    return redirect(url_for('projects.project_detail', project_id=project_id))