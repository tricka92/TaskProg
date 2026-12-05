import random
import string
from datetime import datetime
from database.db_config import db
from database.models import Project, ProjectMember


def create_new_project(name, description, color, owner_id, due_date=None):
    """Создает проект, генерирует код и добавляет владельца в участники."""

    # Генерируем код доступа (например, A1B2-C3D4)
    code_part1 = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    code_part2 = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    access_code = f"{code_part1}-{code_part2}"

    deadline_date = None
    if due_date:
        deadline_date = datetime.strptime(due_date, '%Y-%m-%d').date()

    # Создаем проект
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

    # Добавляем владельца в таблицу участников
    member = ProjectMember(
        project_id=new_project.id,
        user_id=owner_id,
        role='владелец'
    )
    db.session.add(member)
    db.session.commit()

    return new_project

def delete_project_by_id(project_id):
    project = Project.query.get(project_id)
    if project:
        db.session.delete(project)
        db.session.commit()
        return True
    return False