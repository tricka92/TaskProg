import os
from Lab24 import *


def run_tests():
    print("=" * 60)
    print("ДЕМОНСТРАЦИЯ ЛАБОРАТОРНОЙ РАБОТЫ №24 (ЖУРНАЛИРОВАНИЕ)")
    print("=" * 60)

    # Очистка старых логов перед запуском
    for f in ['app.log', 'errors.log', 'audit.log', 'rotating.log', 'lab24_warnings.log']:
        if os.path.exists(f): os.remove(f)

    print("\n--- МОДУЛЬ 1: ОСНОВЫ ---")
    print("[Задание 1.1] Базовое логирование (все уровни):")
    lab_1_1_basic_logging()

    print("\n[Задание 1.2] Консоль + Файл (WARNING):")
    lab_1_2_console_and_file()

    print("\n[Задание 1.3] Наследование (propagate):")
    lab_1_3_hierarchy()

    print("\n--- МОДУЛЬ 2: КОНФИГУРАЦИЯ И СТРУКТУРИРОВАНИЕ ---")
    print("[Задание 2.1] Загрузка конфигурации из .ini...")
    lab_2_1_load_config()

    print("\n[Задание 2.2] Структурированное логирование (JSON в audit.log):")
    lab_2_2_structured_logging("user_123", 150)
    print("  -> Лог записан.")

    print("\n[Задание 2.3] Ротация логов (настройки в .ini).")
    print("  -> Логи пишутся в файлы проекта.")

    print("\n--- МОДУЛЬ 3: ПРАКТИЧЕСКОЕ ПРИМЕНЕНИЕ ---")
    print("[Задание 3.1] Распределенная система (CorrelationId):")
    corr_id = lab_3_1_distributed_correlation()
    print(f"  -> Сквозной ID запроса: {corr_id}")

    print("\n[Задание 3.2] Аудит действий пользователя:")
    lab_3_2_user_audit("admin", "вход в систему", True)
    lab_3_2_user_audit("admin", "удаление проекта", False)
    print("  -> Действия записаны в audit.log")

    print("\n[Задание 3.3] Анализ производительности:")
    lab_3_3_performance_analysis("Чтение базы данных")

    print("\n" + "=" * 60)
    print("ГОТОВО! ПРОВЕРЬТЕ ФАЙЛЫ .log В ПАПКЕ ПРОЕКТА.")
    print("app.log — общие логи")
    print("audit.log — JSON-логи аудита")
    print("errors.log — только ошибки")
    print("=" * 60)


if __name__ == "__main__":
    run_tests()