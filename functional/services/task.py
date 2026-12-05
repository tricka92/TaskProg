from datetime import datetime
from database.db_config import db
from database.models import Task


def create_new_task(project_id, title, description, status, priority, due_date_str, estimated_hours, assignee_id=None):

    due_date = None
    if due_date_str:
        due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date()

    hours = None
    if estimated_hours:
        hours = float(estimated_hours)

    new_task = Task(
        project_id=project_id,
        title=title,
        description=description,
        status=status,
        priority=int(priority),
        due_date=due_date,
        estimated_hours=hours,
        assignee_id=assignee_id
    )

    db.session.add(new_task)
    db.session.commit()

    return new_task