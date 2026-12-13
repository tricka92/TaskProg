import logging
from datetime import datetime
from logging.handlers import RotatingFileHandler
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
LOGS_DIR = BASE_DIR / 'instance' / 'logs'

_CONFIGURED = False


def setup_logging(level_name: str = 'INFO') -> None:
    """Настраивает основной логгер приложения и отдельный логгер аудита."""
    global _CONFIGURED
    LOGS_DIR.mkdir(parents=True, exist_ok=True)

    level = getattr(logging, (level_name or 'INFO').upper(), logging.INFO)

    app_logger = logging.getLogger('taskprog')
    audit_logger = logging.getLogger('AUDIT')

    if _CONFIGURED:
        app_logger.setLevel(level)
        return

    app_logger.setLevel(level)
    app_logger.propagate = False

    formatter = logging.Formatter(
        '%(asctime)s | %(levelname)-7s | %(name)s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S',
    )

    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)

    app_file_handler = RotatingFileHandler(
        LOGS_DIR / 'app.log',
        maxBytes=2 * 1024 * 1024,
        backupCount=5,
        encoding='utf-8',
    )
    app_file_handler.setLevel(logging.DEBUG)
    app_file_handler.setFormatter(formatter)

    app_logger.addHandler(console_handler)
    app_logger.addHandler(app_file_handler)

    audit_logger.setLevel(logging.INFO)
    audit_logger.propagate = False

    audit_formatter = logging.Formatter(
        '%(asctime)s | AUDIT | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S',
    )
    audit_file_handler = RotatingFileHandler(
        LOGS_DIR / 'audit.log',
        maxBytes=2 * 1024 * 1024,
        backupCount=10,
        encoding='utf-8',
    )
    audit_file_handler.setLevel(logging.INFO)
    audit_file_handler.setFormatter(audit_formatter)
    audit_logger.addHandler(audit_file_handler)

    _CONFIGURED = True


def log_audit_event(
    action: str,
    user_id: int | str | None = None,
    status: str = 'OK',
    details: str = '',
) -> None:
    """Записывает событие аудита в отдельный журнал audit.log."""
    setup_logging()
    audit_logger = logging.getLogger('AUDIT')
    ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    uid = user_id if user_id is not None else 'anon'
    safe_details = (details or '').replace('\n', ' ').strip()
    audit_logger.info(
        f"ts={ts} | user_id={uid} | action={action} | status={status} | details={safe_details}"
    )


def get_app_logger(name: str = 'taskprog') -> logging.Logger:
    setup_logging()
    return logging.getLogger(f'taskprog.{name}' if not name.startswith('taskprog') else name)