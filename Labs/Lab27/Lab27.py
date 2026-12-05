import os
from pydoc import HTMLDoc
import pydoc


# Модуль 1

def task_1_1_create_readme():
    """Задание 1.1. Создание README.md"""
    content = """# TaskProg
Информационная система ведения задач и проектов.
## Запуск
pip install -r requirements.txt
python main.py
## Лицензия
MIT
"""
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(content)
    return "README.md создан."


def task_1_2_create_changelog_and_contributing():
    """Задание 1.2. Ведение CHANGELOG.md и CONTRIBUTING.md"""
    changelog = """# Changelog
## [v1.1.0] - 2026-11-23
### Добавлено
- Форма редактирования проекта.
- Генерация PDF-отчетов.
### Исправлено
- Ошибка сохранения даты в БД.
"""
    with open("CHANGELOG.md", "w", encoding="utf-8") as f:
        f.write(changelog)

    contributing = """# Как внести вклад
1. Создайте ветку.
2. Сделайте коммит.
3. Отправьте Pull Request.
"""
    with open("CONTRIBUTING.md", "w", encoding="utf-8") as f:
        f.write(contributing)
    return "CHANGELOG.md и CONTRIBUTING.md созданы."


# Модуль 2

# Задание 2.1. Документирование публичного API (docstring в стиле Google)
def calculate_compound_interest(principal: float, rate: float, years: int) -> float:
    """Вычисляет сложный процент.

    Args:
        principal (float): Начальная сумма.
        rate (float): Годовая ставка (0.05 для 5%).
        years (int): Количество лет.

    Returns:
        float: Итоговая сумма.

    Raises:
        ValueError: Если сумма или годы <= 0.
    """
    if principal <= 0 or years <= 0:
        raise ValueError("Сумма и годы должны быть положительными.")
    return principal * ((1 + rate) ** years)


def task_2_2_generate_html_docs():
    """Задание 2.2. Генерация документации из кода с помощью pydoc."""
    # Генерируем HTML для текущего модуля (Lab27)
    pydoc.writedoc('Lab27')
    return "HTML-документация сгенерирована (Lab27.html)."


def task_2_3_improved_docstring_example():
    """Задание 2.3. Пример улучшенной документации."""
    pass


# Модуль 3

def task_3_1_create_glossary():
    """Задание 3.1. Составление словаря терминов (GLOSSARY.md)"""
    content = """# Словарь терминов
- **Проект**: объединение задач.
- **Задача**: конкретное действие.
- **Владелец**: создатель проекта.
- **Исполнитель**: тот, кто делает задачу.
- **Код доступа**: пароль для входа в проект.
"""
    with open("GLOSSARY.md", "w", encoding="utf-8") as f:
        f.write(content)
    return "GLOSSARY.md создан."


def task_3_2_create_audience_doc():
    """Задание 3.2. Определение целевой аудитории (AUDIENCE.md)"""
    content = """# Целевая аудитория
## 1. Разработчики
- Где искать: README.md, docstring в коде.
## 2. Пользователи
- Где искать: сайт, раздел "Справка".
"""
    with open("AUDIENCE.md", "w", encoding="utf-8") as f:
        f.write(content)
    return "AUDIENCE.md создан."


def task_mini_project_license():
    """Мини-проект. Создание LICENSE"""
    content = "MIT License\n\nCopyright (c) 2026"
    with open("LICENSE", "w", encoding="utf-8") as f:
        f.write(content)
    return "LICENSE создан."

