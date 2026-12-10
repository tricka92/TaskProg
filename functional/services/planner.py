from dataclasses import dataclass
from datetime import date, timedelta
from functional.settings import (
    MAX_HOURS_PER_DAY,
    MAX_TASKS_PER_DAY,
    DEFAULT_TASK_HOURS,
    PLAN_HORIZON_DAYS,
)

EPS = 1e-9  # защита от погрешностей чисел с плавающей точкой


@dataclass
class PlanItem:
    """Одна запись плана: сколько часов конкретной задачи делаем в выбранный день."""
    task: object
    day: date
    hours: float
    is_part: bool  # задача разбита на несколько дней
    is_late: bool  # запланирована позже срока сдачи


def _hours_of(task) -> float:
    hours = float(task.estimated_hours) if task.estimated_hours else 0
    return hours if hours > 0 else DEFAULT_TASK_HOURS


def _sort_key(task):
    """Ближайший срок первым; при равных сроках — выше приоритет (3 важнее 1)."""
    return (task.due_date or date.max, -(task.priority or 2), task.id)


def build_plan(
    tasks,
    start: date,
    max_hours: float = MAX_HOURS_PER_DAY,
    max_tasks: int = MAX_TASKS_PER_DAY,
    horizon_days: int = PLAN_HORIZON_DAYS,
) -> dict:
    """Возвращает {дата: [PlanItem, ...]}. Не зависит от БД."""
    plan = {}
    last_day = start + timedelta(days=horizon_days)

    for task in sorted(tasks, key=_sort_key):
        total = _hours_of(task)
        remaining = total
        day = start

        while remaining > EPS and day <= last_day:
            items = plan.setdefault(day, [])
            free = max_hours - sum(i.hours for i in items)
            if len(items) < max_tasks and free > EPS:
                chunk = min(remaining, free)
                items.append(PlanItem(
                    task=task,
                    day=day,
                    hours=round(chunk, 2),
                    is_part=chunk < total - EPS,
                    is_late=bool(task.due_date and day > task.due_date),
                ))
                remaining -= chunk
            day += timedelta(days=1)

    return plan