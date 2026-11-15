from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, abort
from database.db_config import db
from functional.validators.project_validator import validate_project_data
from functional.services.project import create_new_project
from functional.helpers import login_required, NAV_ITEMS
from database.models import Project, ProjectMember, Task

projects_bp = Blueprint('projects', __name__)

@projects_bp.route('/projects/new', methods=['GET', 'POST'])
@login_required
def create_project():
    if request.method == 'POST':
        name = request.form['name']
        description = request.form.get('description', '')
        color = request.form.get('color', 'cat-1')
        due_date_str = request.form.get('due_date')

        errors = validate_project_data(name, description, due_date_str)
        if errors:
            flash(list(errors.values())[0], 'error')
            return redirect(url_for('projects.create_project'))

        create_new_project(
            name=name,
            description=description,
            color=color,
            owner_id=session.get('user_id'),
            due_date=due_date_str
        )

        flash(f'Проект "{name}" успешно создан!', 'success')
        return redirect(url_for('dashboard'))

    return render_template('project_form.html', nav_items=NAV_ITEMS, active='projects')


@projects_bp.route('/projects')
@login_required
def list_projects():
    user_id = session.get('user_id')
    owned = Project.query.filter_by(owner_id=user_id).all()
    member_of = [m.project for m in ProjectMember.query.filter_by(user_id=user_id).all()]
    all_projects = list(set(owned + member_of))

    projects_data = []
    for p in all_projects:
        p_tasks = p.tasks
        p_done = sum(1 for t in p_tasks if t.status == 'Готово')
        role = "владелец" if p.owner_id == user_id else "участник"
        projects_data.append({
            'id': p.id,
            'name': p.name,
            'color': p.color_class or 'cat-1',
            'done': p_done,
            'total': len(p_tasks),
            'role': role
        })

    return render_template('projects_list.html', nav_items=NAV_ITEMS, active='projects', projects=projects_data)


@projects_bp.route('/projects/<int:project_id>')
@login_required
def project_detail(project_id):
    user_id = session.get('user_id')
    project = Project.query.get_or_404(project_id)

    is_member = ProjectMember.query.filter_by(project_id=project_id, user_id=user_id).first()
    if not is_member and project.owner_id != user_id:
        abort(403)

    tasks = Task.query.filter_by(project_id=project_id).all()
    members = ProjectMember.query.filter_by(project_id=project_id).all()

    return render_template('project_detail.html', nav_items=NAV_ITEMS, active='projects', project=project, tasks=tasks, members=members)


@projects_bp.route('/projects/<int:project_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_project(project_id):
    project = Project.query.get_or_404(project_id)

    if project.owner_id != session.get('user_id'):
        flash('У вас нет прав на редактирование этого проекта.', 'error')
        return redirect(url_for('projects.project_detail', project_id=project.id))

    if request.method == 'POST':
        name = request.form['name']
        description = request.form.get('description', '')
        color = request.form.get('color', 'cat-1')
        due_date_str = request.form.get('due_date')

        errors = validate_project_data(name, description, due_date_str)
        if errors:
            flash(list(errors.values())[0], 'error')
            return redirect(url_for('projects.edit_project', project_id=project.id))

        project.name = name
        project.description = description
        project.color_class = color
        if due_date_str:
            project.deadline = datetime.strptime(due_date_str, '%Y-%m-%d').date()

        db.session.commit()
        flash('Проект успешно обновлен!', 'success')
        return redirect(url_for('projects.project_detail', project_id=project.id))

    return render_template('project_form.html', nav_items=NAV_ITEMS, active='projects', project=project)