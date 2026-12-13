import urllib
from flask_sqlalchemy import SQLAlchemy
from config import AppConfig

db = SQLAlchemy()


def get_db_uri() -> str:
    """Формирует строку подключения к MSSQL из конфигурации."""
    params = urllib.parse.quote_plus(
        f"DRIVER={{{AppConfig.DB_DRIVER}}};"
        f"SERVER={AppConfig.DB_SERVER};"
        f"DATABASE={AppConfig.DB_NAME};"
        f"Trusted_Connection={AppConfig.DB_TRUSTED_CONNECTION};"
        f"TrustServerCertificate={AppConfig.DB_TRUST_CERT};"
    )
    return f"mssql+pyodbc:///?odbc_connect={params}"


def check_db_connection() -> None:
    """Проверяет подключение к базе данных и пишет результат в консоль."""
    try:
        db.session.execute(db.text('SELECT 1'))
        print("Подключение к SQL Server успешно!")
    except Exception as e:
        print(f"Ошибка подключения к БД: {e}")