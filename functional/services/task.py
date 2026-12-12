from datetime import datetime, date
from database.db_config import db
from database.models import Task, TaskAssignee, ProjectMember, Project
from functional.utils.text_utils import normalize_spaces

# Единый список статусов. Роуты и шаблоны берут его отсюда.
STATUSES = ('Новая', 'В работе', 'На проверке', 'Готово')


def _parse_date(value):
    """'2026-12-10' -> date, пустая строка -> None."""
    return datetime.strptime(value, '%Y-%m-%d').date() if value else None


def _parse_hours(value):
    return float(value) if value else None


def _valid_assignee_ids(project_id, assignee_ids):
    """Оставляем только тех, кто реально участник проекта.
    Защита: нельзя назначить постороннего, подделав форму."""
    ids = {int(i) for i in (assignee_ids or []) if str(i).isdigit()}
    if not ids:
        return set()
    rows = ProjectMember.query.filter(
        ProjectMember.project_id == project_id,
        ProjectMember.user_id.in_(ids)
    ).all()
    return {m.user_id for m in rows}


def _resolve_assignee_ids(project_id, assignee_ids):
    """Возвращает ID исполнителей; если список пуст — назначает владельца проекта."""
    valid_ids = _valid_assignee_ids(project_id, assignee_ids)
    if valid_ids:
        return valid_ids

    project = db.session.get(Project, project_id)
    if project and project.owner_id:
        return {project.owner_id}
    return set()


def _apply_status(task, status):
    """Ставит статус и сам ведёт completed_date (нужна для отчётов)."""
    if status == 'Готово' and task.status != 'Готово':
        task.completed_date = date.today()
    elif status != 'Готово':
        task.completed_date = None
    task.status = status


def get_user_tasks(user_id):
    """Все задачи, где пользователь назначен исполнителем (одним запросом)."""
    return (Task.query
            .join(TaskAssignee, TaskAssignee.task_id == Task.id)
            .filter(TaskAssignee.user_id == user_id)
            .all())


def create_new_task(project_id, title, description, status, priority,
                    due_date_str, estimated_hours, assignee_ids=None):
    task = Task(
        project_id=project_id,
        title=normalize_spaces(title),
        description=normalize_spaces(description),
        status='Новая',
        priority=int(priority),
        due_date=_parse_date(due_date_str),
        estimated_hours=_parse_hours(estimated_hours),
    )
    _apply_status(task, status if status in STATUSES else 'Новая')
    db.session.add(task)
    db.session.flush()  # получаем task.id, транзакция ещё открыта

    for uid in _resolve_assignee_ids(project_id, assignee_ids):
        db.session.add(TaskAssignee(task_id=task.id, user_id=uid))

    db.session.commit()
    return task


def update_task(task, title, description, status, priority,
                due_date_str, estimated_hours, assignee_ids=None):
    """Обновляет поля задачи и синхронизирует список исполнителей."""
    task.title = normalize_spaces(title)
    task.description = normalize_spaces(description)
    task.priority = int(priority)
    task.due_date = _parse_date(due_date_str)
    task.estimated_hours = _parse_hours(estimated_hours)
    _apply_status(task, status if status in STATUSES else task.status)

    new_ids = _resolve_assignee_ids(task.project_id, assignee_ids)
    current_ids = {a.user_id for a in task.assignees}

    for a in list(task.assignees):  # убрать снятых галочкой
        if a.user_id not in new_ids:
            db.session.delete(a)

    for uid in new_ids - current_ids:  # добавить новых
        db.session.add(TaskAssignee(task_id=task.id, user_id=uid))

    db.session.commit()
    return task


def set_task_status(task, status):
    """Быстрая смена статуса. Возвращает False, если статус недопустим."""
    if status not in STATUSES:
        return False
    _apply_status(task, status)
    db.session.commit()
    return True


def get_assignee_tasks_grouped(user_id: int):
    assignments = TaskAssignee.query.filter_by(user_id=user_id).all()
    tasks = [a.task for a in assignments if a.task is not None]
    active_tasks = [t for t in tasks if t.status != 'Готово']
    done_tasks = [t for t in tasks if t.status == 'Готово']
    return active_tasks, done_tasks


def delete_task(task):
    db.session.delete(task)  # исполнители удалятся каскадом (см. models.py)
    db.session.commit()