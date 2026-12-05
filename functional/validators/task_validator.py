def validate_task_data(title: str, description: str) -> dict:
    """Проверяет данные задачи. Возвращает словарь с ошибками."""
    errors = {}

    # Проверка названия (минимум 3 символа)
    if not title or len(title.strip()) < 3:
        errors['title'] = 'Название должно быть не короче 3 символов.'

    # Проверка описания (обязательное, минимум 3 символа)
    if not description or len(description.strip()) < 3:
        errors['description'] = 'Описание задачи обязательно для заполнения (мин. 3 символа).'

    return errors