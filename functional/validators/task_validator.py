from datetime import datetime

ALLOWED_STATUSES = ('Новая', 'В работе', 'На проверке', 'Готово')
ALLOWED_PRIORITIES = (1, 2, 3)


def validate_task_data(
    title: str,
    description: str,
    status: str | None = None,
    priority: int | str | None = None,
    due_date_str: str | None = None,
    estimated_hours: float | str | None = None,
) -> dict:
    """Проверяет данные задачи (обязательные поля, формат даты, часы, статус и приоритет)."""
    errors = {}
    clean_title = (title or '').strip()
    clean_desc = (description or '').strip()

    if len(clean_title) < 3:
        errors['title'] = 'Название должно быть не короче 3 символов.'
    elif len(clean_title) > 200:
        errors['title'] = 'Название задачи не должно превышать 200 символов.'

    if len(clean_desc) < 3:
        errors['description'] = 'Описание задачи обязательно для заполнения (мин. 3 символа).'
    elif len(clean_desc) > 4000:
        errors['description'] = 'Описание задачи слишком длинное (максимум 4000 символов).'

    if status is not None and str(status).strip() and str(status).strip() not in ALLOWED_STATUSES:
        errors['status'] = 'Недопустимый статус задачи.'

    if priority is not None and str(priority).strip() != '':
        try:
            p_val = int(priority)
            if p_val not in ALLOWED_PRIORITIES:
                errors['priority'] = 'Приоритет должен быть от 1 до 3.'
        except (ValueError, TypeError):
            errors['priority'] = 'Некорректное значение приоритета.'

    if due_date_str:
        try:
            datetime.strptime(str(due_date_str).strip(), '%Y-%m-%d').date()
        except ValueError:
            errors['due_date'] = 'Некорректный формат даты (ожидается ГГГГ-ММ-ДД).'

    if estimated_hours is not None and str(estimated_hours).strip() != '':
        try:
            hours = float(estimated_hours)
            if hours < 0 or hours > 1000:
                errors['estimated_hours'] = 'Оценка времени должна быть в диапазоне от 0 до 1000 часов.'
        except (ValueError, TypeError):
            errors['estimated_hours'] = 'Оценка времени должна быть числом.'

    return errors