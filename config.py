import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def _env_bool(name: str, default: bool) -> bool:
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw.strip().lower() in ('1', 'true', 'yes', 'on')


def _env_int(name: str, default: int) -> int:
    raw = os.environ.get(name)
    if raw is None or not raw.strip():
        return default
    try:
        return int(raw.strip())
    except ValueError:
        return default


def _env_float(name: str, default: float) -> float:
    raw = os.environ.get(name)
    if raw is None or not raw.strip():
        return default
    try:
        return float(raw.strip().replace(',', '.'))
    except ValueError:
        return default


class AppConfig:
    """Конфигурация приложения TaskProg с поддержкой переменных окружения."""

    # Общие и сетевые настройки Flask
    APP_ENV = os.environ.get('TASKPROG_ENV', 'development').strip()
    SECRET_KEY = os.environ.get('SECRET_KEY', 'super_secret_key_for_taskprog_2026')
    HOST = os.environ.get('TASKPROG_HOST', '127.0.0.1').strip()
    PORT = _env_int('TASKPROG_PORT', 5000)
    DEBUG = _env_bool('TASKPROG_DEBUG', True)

    # Локализация и логирование
    DEFAULT_LANGUAGE = os.environ.get('TASKPROG_LANG', 'ru').strip().lower()
    LOG_LEVEL = os.environ.get('TASKPROG_LOG_LEVEL', 'INFO').strip().upper()
    LOCALES_DIR = Path(os.environ.get('TASKPROG_LOCALES_DIR', str(BASE_DIR / 'locales')))
    LOGS_DIR = Path(os.environ.get('TASKPROG_LOGS_DIR', str(BASE_DIR / 'instance' / 'logs')))
    REPORTS_DIR = Path(os.environ.get('TASKPROG_REPORTS_DIR', str(BASE_DIR / 'instance' / 'reports')))

    # Параметры планировщика нагрузки
    MAX_HOURS_PER_DAY = _env_float('MAX_HOURS_PER_DAY', 6.0)
    MAX_TASKS_PER_DAY = _env_int('MAX_TASKS_PER_DAY', 3)
    DEFAULT_TASK_HOURS = _env_float('DEFAULT_TASK_HOURS', 1.0)
    PLAN_HORIZON_DAYS = _env_int('PLAN_HORIZON_DAYS', 60)
    VISIBLE_DAYS = _env_int('VISIBLE_DAYS', 14)

    # Параметры MSSQL
    DB_SERVER = os.environ.get('DB_SERVER', r'localhost\SQLEXPRESS').strip()
    DB_NAME = os.environ.get('DB_NAME', 'TaskProgDB').strip()
    DB_DRIVER = os.environ.get('DB_DRIVER', 'ODBC Driver 17 for SQL Server').strip()
    DB_TRUSTED_CONNECTION = os.environ.get('DB_TRUSTED_CONNECTION', 'yes').strip()
    DB_TRUST_CERT = os.environ.get('DB_TRUST_CERT', 'yes').strip()
    SQLALCHEMY_TRACK_MODIFICATIONS = False