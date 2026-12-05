from Lab25 import (
    get_text,
    get_greeting,
    task_3_1_financial_report,
    task_project_converter
)


def run_tests():
    print("=" * 60)
    print("ЛАБОРАТОРНАЯ РАБОТА №25 (ЛОКАЛИЗАЦИЯ)")
    print("=" * 60)

    print("\n--- МОДУЛЬ 1: ИНТЕРНАЦИОНАЛИЗАЦИЯ КОДА ---")
    print("[Задание 1.1] Вынос строк в словарь")
    print(f"  RU: {get_text('ru', 'greeting')} | {get_text('ru', 'menu_1')}")
    print(f"  EN: {get_text('en', 'greeting')} | {get_text('en', 'menu_1')}")

    print("\n--- МОДУЛЬ 2: РАБОТА С СИСТЕМОЙ ЛОКАЛИЗАЦИИ ---")
    print("[Задание 2.1] Использование gettext")
    print(f"  EN: {get_greeting('en')}")
    print(f"  RU: {get_greeting('ru')}")

    print("\n--- МОДУЛЬ 3: ФОРМАТИРОВАНИЕ ДАННЫХ ---")
    print("[Задание 3.1] Финансовый отчет")

    report_us = task_3_1_financial_report('en_US')
    print("  США (en_US):")
    print(f"    Валюта: {report_us['currency']}")
    print(f"    Процент: {report_us['percent']}")
    print(f"    Дата: {report_us['date']}")

    report_de = task_3_1_financial_report('de_DE')
    print("\n  Германия (de_DE):")
    print(f"    Валюта: {report_de['currency']}")
    print(f"    Процент: {report_de['percent']}")
    print(f"    Дата: {report_de['date']}")

    print("\n--- ПРОЕКТ: КОНВЕРТЕР ВЕЛИЧИН ---")
    print("[Проект] Конвертация 10 миль в километры:")
    print(f"  США (en_US): {task_project_converter('10.0', 'en_US')}")
    print(f"  Германия (de_DE): {task_project_converter('10,0', 'de_DE')}")

    print("\n" + "=" * 60)


if __name__ == "__main__":
    run_tests()