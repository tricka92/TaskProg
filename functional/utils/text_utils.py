import re
from collections import Counter

EMAIL_RE = re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')
DATE_DDMMYYYY_RE = re.compile(r'\b(0[1-9]|[12]\d|3[01])\.(0[1-9]|1[0-2])\.(\d{4})\b')
USERNAME_RE = re.compile(r'^[A-Za-z0-9_.-]{3,32}$')
ACCESS_CODE_RE = re.compile(r'^[A-Z0-9]{4}-[A-Z0-9]{4}$')


def normalize_spaces(text: str) -> str:
    """Схлопывает повторяющиеся пробельные символы и обрезает края."""
    if not text:
        return ''
    return re.sub(r'\s+', ' ', str(text)).strip()


def clean_text(text: str) -> str:
    """Удаляет лишние пробелы и спецсимволы из текста, сохраняя базовую пунктуацию."""
    if not text:
        return ''
    cleaned = re.sub(r'[^\w\s\.\-\!\?]', '', str(text))
    return normalize_spaces(cleaned)


def word_frequency(text: str) -> dict[str, int]:
    """Подсчитывает частоту слов в тексте (без учёта регистра)."""
    if not text:
        return {}
    words = re.findall(r"[A-Za-zА-Яа-яЁё0-9_]+", text.lower())
    return dict(Counter(words))


def extract_emails(text: str) -> list[str]:
    """Извлекает все email-адреса из строки."""
    return EMAIL_RE.findall(text or '')


def extract_dates_ddmmyyyy(text: str) -> list[str]:
    """Находит все совпадения дат формата DD.MM.YYYY."""
    return [m.group(0) for m in DATE_DDMMYYYY_RE.finditer(text or '')]


def mask_email(email: str) -> str:
    """Маскирует локальную часть email (например, user***@example.com)."""
    if not email or '@' not in email:
        return email or ''
    local, domain = email.split('@', 1)
    if len(local) <= 1:
        masked_local = '*'
    else:
        masked_local = local[0] + '***'
    return f'{masked_local}@{domain}'


def is_valid_username(username: str) -> bool:
    """Проверяет логин: латиница, цифры, точки/подчеркивания/дефисы, 3-32 символа."""
    return bool(USERNAME_RE.match((username or '').strip()))


def is_valid_access_code(code: str) -> bool:
    """Проверяет код доступа проекта формата XXXX-XXXX."""
    return bool(ACCESS_CODE_RE.match((code or '').strip().upper()))