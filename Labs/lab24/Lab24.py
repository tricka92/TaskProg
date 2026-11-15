import logging
import logging.config
import time
import os
import uuid


# ==========================================
# МОДУЛЬ 1: ОСНОВЫ (Задания 1.1, 1.2, 1.3)
# ==========================================

def lab_1_1_basic_logging():
    """Задание 1.1. Создать логгер и записать сообщения разных уровней."""
    logger = logging.getLogger("basic_logger")
    logger.setLevel(logging.DEBUG)

    # Чтобы не дублировать вывод в консоль при повторных запусках
    if not logger.handlers:
        console = logging.StreamHandler()
        console.setFormatter(logging.Formatter('%(levelname)s: %(message)s'))
        logger.addHandler(console)

    logger.debug("Это отладочное сообщение (DEBUG)")
    logger.info("Это информационное сообщение (INFO)")
    logger.warning("Это предупреждение (WARNING)")
    logger.error("Это ошибка (ERROR)")
    logger.critical("Это критическая ошибка (CRITICAL)")


def lab_1_2_console_and_file():
    """Задание 1.2. DEBUG/INFO в консоль, WARNING+ в файл."""
    logger = logging.getLogger("dual_logger")
    logger.setLevel(logging.DEBUG)
    logger.handlers.clear()  # Очищаем старые

    # Обработчик для консоли (всё)
    console = logging.StreamHandler()
    console.setLevel(logging.DEBUG)

    # Обработчик для файла (только WARNING и выше)
    file_handler = logging.FileHandler('lab24_warnings.log', encoding='utf-8')
    file_handler.setLevel(logging.WARNING)

    logger.addHandler(console)
    logger.addHandler(file_handler)

    logger.debug("Это уйдет только в консоль")
    logger.warning("Это уйдет и в консоль, и в файл lab24_warnings.log")


def lab_1_3_hierarchy():
    """Задание 1.3. Иерархия логгеров (propagate)."""
    parent_logger = logging.getLogger("parent")
    parent_logger.setLevel(logging.INFO)

    child_logger = logging.getLogger("parent.child")
    # child_logger.setLevel(logging.DEBUG)

    if not parent_logger.handlers:
        console = logging.StreamHandler()
        console.setFormatter(logging.Formatter('[%(name)s] %(levelname)s: %(message)s'))
        parent_logger.addHandler(console)

    print("  -> Родитель пишет INFO:")
    parent_logger.info("Сообщение от родителя")

    print("  -> Дочерний пишет DEBUG (должен проигнорироваться, т.к. наследует INFO от родителя):")
    child_logger.debug("Это сообщение НЕ появится")

    print("  -> Дочерний пишет ERROR (передается родителю через propagate):")
    child_logger.error("Сообщение от дочернего логгера (появилось через родителя)")


# ==========================================
# МОДУЛЬ 2: КОНФИГУРАЦИЯ И СТРУКТУРИРОВАНИЕ (Задания 2.1, 2.2, 2.3)
# ==========================================

def lab_2_1_load_config():
    """Задание 2.1. Загрузка конфигурации из файла .ini."""
    # Применяем конфиг
    logging.config.fileConfig('lab24_config.ini', disable_existing_loggers=False)
    logger = logging.getLogger("root")
    logger.info("Конфигурация из .ini успешно загружена!")


def lab_2_2_structured_logging(user_id: str, exec_time: int):
    """Задание 2.2. Структурированное логирование (JSON) с контекстом."""
    logger = logging.getLogger("AUDIT")
    # Передаем дополнительные данные через extra
    logger.info("Действие пользователя", extra={'userId': user_id, 'executionTimeMs': exec_time})


def lab_2_3_rotation_demo():
    """Задание 2.3. Демонстрация ротации (запись в rotating.log)."""
    # Конфиг для ротации уже в файле .ini (handler_rotateHandler)
    logger = logging.getLogger("rotate_test")
    logger.addHandler(logging.getLogger('root').handlers[0])  # Для консоли
    # В реальности нужно отдельно добавить RotatingFileHandler из конфига
    logging.getLogger('root').info("Демонстрация ротации: этот лог пишется в файл (см. конфиг)")


# ==========================================
# МОДУЛЬ 3: ПРАКТИЧЕСКОЕ ПРИМЕНЕНИЕ (Задания 3.1, 3.2, 3.3)
# ==========================================

def lab_3_1_distributed_correlation():
    """Задание 3.1. Логирование с CorrelationId (имитация двух сервисов)."""
    corr_id = str(uuid.uuid4())[:8]
    logger_a = logging.getLogger("service_a")
    logger_b = logging.getLogger("service_b")

    # Имитация обработки запроса
    logger_a.info(f"[CorrID: {corr_id}] Сервис А начал обработку")
    logger_b.info(f"[CorrID: {corr_id}] Сервис Б получил запрос от А")
    logger_a.info(f"[CorrID: {corr_id}] Сервис А завершил обработку")

    return corr_id


def lab_3_2_user_audit(username: str, action: str, success: bool):
    """Задание 3.2. Аудит действий пользователя в отдельный файл."""
    audit_logger = logging.getLogger("AUDIT")
    status = "УСПЕШНО" if success else "ОШИБКА"
    # Логируем в JSON формате (см. конфиг .ini)
    audit_logger.info(f"Пользователь {username} выполнил {action}",
                      extra={'userId': username, 'executionTimeMs': 0})


def lab_3_3_performance_analysis(operation_name: str):
    """Задание 3.3. Анализ производительности (замер времени)."""
    logger = logging.getLogger("performance")
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        console = logging.StreamHandler()
        console.setFormatter(logging.Formatter('%(levelname)s: %(message)s'))
        logger.addHandler(console)

    start_time = time.time()

    # Имитация "долгой" операции
    print(f"  (Выполняется операция '{operation_name}'...)")
    time.sleep(0.5)  # Задержка 0.5 сек

    duration = int((time.time() - start_time) * 1000)

    if duration > 1000:
        logger.warning(f"ОПЕРАЦИЯ '{operation_name}' ЗАНЯЛА {duration} мс (медленно!)")
    else:
        logger.info(f"Операция '{operation_name}' выполнена за {duration} мс")