import random
import string
from datetime import datetime
from database.db_config import db
from database.models import Project, ProjectMember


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
