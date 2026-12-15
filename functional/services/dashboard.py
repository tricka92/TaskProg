from datetime import date, datetime, timedelta
from flask import session

from config import AppConfig
from database.db_config import db
from database.models import User
from functional.services.planner import build_plan
from functional.services.project import build_project_summaries
from functional.services.task import get_user_tasks
from functional.utils.dates import format_day_title, get_greeting

UPCOMING_LIMIT = 5  # сколько ближайших сроков показывать


def get_planner_limits() -> tuple[float, int]:
    """Возвращает активные лимиты (max_hours_per_day, max_tasks_per_day) с учётом сессии и AppConfig."""
    default_hours = float(AppConfig.MAX_HOURS_PER_DAY)
    default_tasks = int(AppConfig.MAX_TASKS_PER_DAY)

    raw_hours = session.get('max_hours_per_day')
    raw_tasks = session.get('max_tasks_per_day')

    try:
        hours = float(raw_hours) if raw_hours is not None else default_hours
        if not (0.5 <= hours <= 24.0):
            hours = default_hours
    except (ValueError, TypeError):
        hours = default_hours

    try:
        tasks_limit = int(raw_tasks) if raw_tasks is not None else default_tasks
        if not (1 <= tasks_limit <= 20):
            tasks_limit = default_tasks
    except (ValueError, TypeError):
        tasks_limit = default_tasks

    return round(hours, 1), tasks_limit


def get_dashboard_data(user_id, day_offset=0):
    user = db.session.get(User, user_id)
    today = date.today()
    visible_days = int(AppConfig.VISIBLE_DAYS)
    max_hours, max_tasks = get_planner_limits()

    # Какой день показываем: 0 = сегодня, 1 = завтра, ... (с ограничением)
    day_offset = max(0, min(day_offset, visible_days - 1))
    target_day = today + timedelta(days=day_offset)

    my_tasks = get_user_tasks(user_id)
    active = [t for t in my_tasks if t.status != 'Готово']
    plan = build_plan(active, today, max_hours=max_hours, max_tasks=max_tasks)
    day_items = plan.get(target_day, [])

    stats = {
        'total': len(my_tasks),
        'done': len(my_tasks) - len(active),
        'overdue': sum(1 for t in active if t.due_date and t.due_date < today),
        'today': len(plan.get(today, [])),
    }

    upcoming = sorted(
        (t for t in active if t.due_date and t.due_date >= today),
        key=lambda t: t.due_date,
    )[:UPCOMING_LIMIT]

    projects = build_project_summaries(user_id)

    return {
        'user_name': (user.display_name if user else None) or (user.username if user else ''),
        'greeting': get_greeting(datetime.now().hour),
        'today_str': today,
        'stats': stats,
        'projects': projects,
        'has_projects': len(projects) > 0,
        'has_active_tasks': len(active) > 0,
        'upcoming_tasks': upcoming,
        # --- план на выбранный день ---
        'day_items': day_items,
        'day_title': format_day_title(target_day, today),
        'day_date': target_day,
        'day_offset': day_offset,
        'prev_offset': day_offset - 1 if day_offset > 0 else None,
        'next_offset': day_offset + 1 if day_offset < visible_days - 1 else None,
        'day_hours': round(sum(i.hours for i in day_items), 1),
        'max_hours': max_hours,
        'max_tasks': max_tasks,
    }
