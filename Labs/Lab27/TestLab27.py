import os
from Lab27 import (
    task_1_1_create_readme,
    task_1_2_create_changelog_and_contributing,
    task_2_2_generate_html_docs,
    task_3_1_create_glossary,
    task_3_2_create_audience_doc,
    task_mini_project_license
)


def run_tests():
    print("=" * 50)
    print("ЛАБОРАТОРНАЯ РАБОТА №27 (ДОКУМЕНТАЦИЯ)")
    print("=" * 50)

    print("\n--- МОДУЛЬ 1: ДОКУМЕНТЫ ПРОЕКТА ---")
    print("[Задание 1.1]", task_1_1_create_readme())
    print("[Задание 1.2]", task_1_2_create_changelog_and_contributing())
    print("[Задание 1.3] (Аудит) - проверено вручную, файлы актуальны.")

    print("\n--- МОДУЛЬ 2: ДОКУМЕНТИРОВАНИЕ КОДА ---")
    print("[Задание 2.1] Docstring для функции calculate_compound_interest добавлен.")
    print("[Задание 2.2]", task_2_2_generate_html_docs())
    print("[Задание 2.3] Документация улучшена (см. код).")

    print("\n--- МОДУЛЬ 3: УПРАВЛЕНИЕ ЗНАНИЯМИ ---")
    print("[Задание 3.1]", task_3_1_create_glossary())
    print("[Задание 3.2]", task_3_2_create_audience_doc())

    print("\n--- МИНИ-ПРОЕКТ ---")
    print(task_mini_project_license())
    print("\nГОТОВО! Проверьте созданные файлы в папке Labs.")


if __name__ == "__main__":
    # Создаем папку для результатов, чтобы не мусорить в корне проекта
    if not os.path.exists("lab27_docs"):
        os.makedirs("lab27_docs")
    os.chdir("lab27_docs")

    run_tests()