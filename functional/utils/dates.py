from datetime import date

WEEKDAYS_RU = [
    'Понедельник', 'Вторник', 'Среда', 'Четверг',
    'Пятница', 'Суббота', 'Воскресенье'
]


def format_date(value) -> str:
    """date -> '10.12.2026'. Пустое значение -> пустая строка."""
    return value.strftime('%d.%m.%Y') if value else ''


def format_day_title(day: date, today: date) -> str:
    """Сегодня / Завтра / Послезавтра / 'Среда, 10.12'."""
    delta = (day - today).days
    if delta == 0:
        return 'Сегодня'
    if delta == 1:
        return 'Завтра'
    if delta == 2:
        return 'Послезавтра'
    return f"{WEEKDAYS_RU[day.weekday()]}, {day.strftime('%d.%m')}"


def get_greeting(hour: int) -> str:
    if hour < 12:
        return "Доброе утро"
    if hour < 18:
        return "Добрый день"
    return "Добрый вечер"