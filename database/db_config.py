import urllib
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def get_db_uri():
    # Твое точное имя сервера из SSMS
    server = 'localhost\\SQLEXPRESS'
    database = 'TaskProgDB'

    params = urllib.parse.quote_plus(
        f"DRIVER={{ODBC Driver 17 for SQL Server}};"
        f"SERVER={server};"
        f"DATABASE={database};"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )
    return f"mssql+pyodbc:///?odbc_connect={params}"

def check_db_connection():
    """Проверяет подключение к базе данных и пишет результат в консоль."""
    from database.db_config import db
    try:
        db.session.execute(db.text('SELECT 1'))
        print("Подключение к SQL Server успешно!")
    except Exception as e:
        print(f"Ошибка подключения к БД: {e}")