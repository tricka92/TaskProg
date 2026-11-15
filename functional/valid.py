import re

# Задание 2.2 из лабы (валидация логина) -> Используем для проверки названий проектов/задач
def validate_project_name(name: str) -> bool:
    """Проверяет, что название проекта не пустое и не состоит из пробелов."""
    if not name or not name.strip():
        return False
    # Разрешаем русские, латинские буквы, цифры, пробелы и дефисы
    pattern = r'^[A-Za-zА-Яа-я0-9\s\-]{2,100}$'
    return bool(re.match(pattern, name.strip()))

# Задание 3.1 из лабы (валидация модели статьи) -> Адаптировано для задачи
def validate_task_data(title: str, hours: float) -> dict:
    """
    Проверяет данные задачи. Возвращает словарь с ошибками (пустой, если всё ок).
    """
    errors = {}
    if not title or len(title.strip()) < 3:
        errors['title'] = 'Название должно быть не короче 3 символов'
    if hours is not None and hours <= 0:
        errors['hours'] = 'Количество часов должно быть больше нуля'
    return errors

# Задание 1.1 (Валидация параметров метода) -> Адаптировано для проверки дат
def validate_dates(start_date, end_date) -> bool:
    """Проверяет, что дата окончания не раньше даты начала."""
    if start_date and end_date:
        return end_date >= start_date
    return True

# Задание 3.3 (Валидация при импорте из CSV) -> Утилита для очистки текста
def clean_text(text: str) -> str:
    """Удаляет лишние пробелы и спецсимволы из текста."""
    if not text:
        return ""
    # Оставляем буквы, цифры, пробелы и базовую пунктуацию
    text = re.sub(r'[^\w\s\.\,\-\!]', '', text)
    # Убираем множественные пробелы
    text = re.sub(r'\s+', ' ', text).strip()
    return text