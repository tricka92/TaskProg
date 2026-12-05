import re
from datetime import datetime


def validate_project_name(name: str) -> bool:
    """Проверяет, что название проекта корректно."""
    if not name or not name.strip():
        return False
    pattern = r'^[A-Za-zА-Яа-я0-9\s\-_]{2,100}$'
    return bool(re.match(pattern, name.strip()))


def validate_project_data(name, description, due_date_str):
    """Проверяет данные для создания/редактирования проекта."""
    errors = {}

    if not name or len(name.strip()) < 3:
        errors['name'] = "Название должно быть не короче 3 символов."
    elif not validate_project_name(name):
        errors['name'] = "Название содержит недопустимые символы."

    if due_date_str:
        try:
            datetime.strptime(due_date_str, '%Y-%m-%d').date()
        except ValueError:
            errors['due_date'] = "Некорректный формат даты."

    return errors