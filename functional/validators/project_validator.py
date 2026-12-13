import re
from datetime import datetime, date

PROJECT_NAME_RE = re.compile(r'^[A-Za-zА-Яа-яЁё0-9\s\-_]{2,100}$')


def validate_project_name(name: str) -> bool:
    """Проверяет, что название проекта корректно по формату и длине."""
    if not name or not name.strip():
        return False
    return bool(PROJECT_NAME_RE.match(name.strip()))


def validate_project_data(name, description, due_date_str, allow_past_deadline: bool = True) -> dict:
    """Проверяет данные для создания/редактирования проекта (синтаксис и семантика)."""
    errors = {}
    clean_name = (name or '').strip()

    if len(clean_name) < 3:
        errors['name'] = 'Название должно быть не короче 3 символов.'
    elif not validate_project_name(clean_name):
        errors['name'] = 'Название содержит недопустимые символы.'

    if description is not None and len(str(description).strip()) > 2000:
        errors['description'] = 'Описание проекта слишком длинное (максимум 2000 символов).'

    if due_date_str:
        try:
            parsed_date = datetime.strptime(str(due_date_str).strip(), '%Y-%m-%d').date()
            if not allow_past_deadline and parsed_date < date.today():
                errors['due_date'] = 'Срок сдачи проекта не может быть в прошлом.'
        except ValueError:
            errors['due_date'] = 'Некорректный формат даты (ожидается ГГГГ-ММ-ДД).'

    return errors