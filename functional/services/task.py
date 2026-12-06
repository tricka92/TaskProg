import re
from datetime import datetime, date
from database.db_config import db
from database.models import Task, TaskAssignee, ProjectMember


def _parse_date(value):
    """'2026-12-10' -> date, пустая строка -> None."""
    return datetime.strptime(value, '%Y-%m-%d').date() if value else None


def _parse_hours(value):
    return float(value) if value else None


def _valid_assignee_ids(project_id, assignee_ids):
    """Оставляем только тех, кто реально участник этого проекта.
    Защита: нельзя назначить на задачу постороннего, подделав форму."""
    ids = {int(i) for i in (assignee_ids or []) if str(i).isdigit()}
    if not ids:
        return set()
    rows = ProjectMember.query.filter(
        ProjectMember.project_id == project_id,
        ProjectMember.user_id.in_(ids)
    ).all()
    return {m.user_id for m in rows}


def create_new_task(project_id, title, description, status, priority,
                    due_date_str, estimated_hours, assignee_ids=None):
    task = Task(
        project_id=project_id,
        title=title,
        description=description,
        status=status,
        priority=int(priority),
        due_date=_parse_date(due_date_str),
        estimated_hours=_parse_hours(estimated_hours),
        completed_date=date.today() if status == 'Готово' else None
    )
    db.session.add(task)
    db.session.flush()          # получаем task.id, не завершая транзакцию

    for uid in _valid_assignee_ids(project_id, assignee_ids):
        db.session.add(TaskAssignee(task_id=task.id, user_id=uid))

    db.session.commit()
    return task


def clean_text(text: str) -> str:
    """Удаляет лишние пробелы и спецсимволы из текста."""
    if not text:
        return ""
    text = re.sub(r'[^\w\s\.\-\!]', '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text