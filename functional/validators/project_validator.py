import re
from datetime import datetime

def validate_project_data(name, description, due_date_str):
    """
    Проверяет данные для создания проекта.
    Возвращает словарь с ошибками. Если словарь пустой - всё ок.
    """
    errors = {}

    # 1. Проверка названия (от 3 до 100 символов)
    if not name or len(name.strip()) < 3:
        errors['name'] = "Название должно быть не короче 3 символов."
    elif len(name) > 100:
        errors['name'] = "Название слишком длинное (максимум 100 символов)."

    # 2. Проверка даты (если введена)
    if due_date_str:
        try:
            due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date()
        except ValueError:
            errors['due_date'] = "Некорректный формат даты."

    return errors