import random
import string
from datetime import datetime
from database.db_config import db
from database.models import Project, ProjectMember, TaskAssignee


def create_new_project(name, description, color, owner_id, due_date=None):
    """Создаёт проект, генерирует код и добавляет владельца в участники."""
    code_part1 = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    code_part2 = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    access_code = f"{code_part1}-{code_part2}"

    deadline_date = None
    if due_date:
        deadline_date = datetime.strptime(due_date, '%Y-%m-%d').date()

    new_project = Project(
        name=name,
        description=description,
        color_class=color,
        owner_id=owner_id,
        access_code=access_code,
        deadline=deadline_date
    )
    db.session.add(new_project)
    db.session.commit()

    member = ProjectMember(
        project_id=new_project.id,
        user_id=owner_id,
        role='владелец'
    )
    db.session.add(member)
    db.session.commit()

    return new_project


def delete_project_by_id(project_id):
    project = db.session.get(Project, project_id)
    if project:
        db.session.delete(project)
        db.session.commit()
        return True
    return False


def get_user_projects(user_id):
    """Проекты, где пользователь владелец или участник (без дублей)."""
    owned = Project.query.filter_by(owner_id=user_id).all()
    member_of = [m.project for m in ProjectMember.query.filter_by(user_id=user_id).all()]
    return list({p.id: p for p in owned + member_of}.values())


def build_project_summaries(user_id):
    """Данные для карточек проектов: прогресс и роль пользователя."""
    summaries = []
    for p in get_user_projects(user_id):
        done = sum(1 for t in p.tasks if t.status == 'Готово')
        summaries.append({
            'id': p.id,
            'name': p.name,
            'color': p.color_class or 'cat-1',
            'done': done,
            'total': len(p.tasks),
            'role': 'владелец' if p.owner_id == user_id else 'участник',
        })
    return summaries


def remove_project_member(project_id: int, target_user_id: int, actor_user_id: int):
    """Удаляет участника из проекта. Возвращает (ok: bool, message: str)."""
    project = db.session.get(Project, project_id)
    if not project:
        return False, 'Проект не найден.'

    if project.owner_id != actor_user_id:
        return False, 'Только владелец проекта может удалять участников.'

    if target_user_id == project.owner_id:
        return False, 'Владельца проекта нельзя удалить.'

    member = ProjectMember.query.filter_by(
        project_id=project_id,
        user_id=target_user_id
    ).first()
    if not member:
        return False, 'Участник не найден в этом проекте.'

    # Снимаем назначение этого пользователя с задач проекта
    project_task_ids = [t.id for t in project.tasks]
    if project_task_ids:
        TaskAssignee.query.filter(
            TaskAssignee.user_id == target_user_id,
            TaskAssignee.task_id.in_(project_task_ids)
        ).delete(synchronize_session=False)

    db.session.delete(member)
    db.session.commit()
    return True, 'Участник удалён из проекта.'