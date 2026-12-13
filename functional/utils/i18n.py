import json
from datetime import date, datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
LOCALES_DIR = BASE_DIR / 'locales'

SUPPORTED_LANGUAGES = ('ru', 'en')
DEFAULT_LANGUAGE = 'ru'

_CATALOG_CACHE: dict[str, dict[str, str]] | None = None


def _load_catalogs() -> dict[str, dict[str, str]]:
    global _CATALOG_CACHE
    if _CATALOG_CACHE is not None:
        return _CATALOG_CACHE

    catalogs: dict[str, dict[str, str]] = {}
    for lang in SUPPORTED_LANGUAGES:
        path = LOCALES_DIR / f'{lang}.json'
        if path.exists():
            data = json.loads(path.read_text(encoding='utf-8'))
            catalogs[lang] = {str(k): str(v) for k, v in data.items()} if isinstance(data, dict) else {}
        else:
            catalogs[lang] = {}

    _CATALOG_CACHE = catalogs
    return _CATALOG_CACHE


def normalize_lang(lang: str | None) -> str:
    """Приводит код языка к поддерживаемому ('ru' или 'en')."""
    if not lang:
        return DEFAULT_LANGUAGE
    code = str(lang).strip().lower()[:2]
    return code if code in SUPPORTED_LANGUAGES else DEFAULT_LANGUAGE


def translate(key: str, lang: str | None = None, **kwargs) -> str:
    """Возвращает строку перевода по ключу из JSON-ресурсов с откатом на язык по умолчанию."""
    locale = normalize_lang(lang)
    catalogs = _load_catalogs()
    primary = catalogs.get(locale, {})
    fallback = catalogs.get(DEFAULT_LANGUAGE, {})
    template = primary.get(key) or fallback.get(key) or key

    if kwargs:
        try:
            return template.format(**kwargs)
        except (KeyError, ValueError):
            return template
    return template


def format_locale_date(value: date | datetime | str | None, lang: str | None = None) -> str:
    """Форматирует дату под локаль: dd.MM.yyyy для ru, MM/dd/yyyy для en."""
    if not value:
        return '—'
    if isinstance(value, datetime):
        dt = value.date()
    elif isinstance(value, date):
        dt = value
    else:
        raw = str(value).strip()
        for fmt in ('%Y-%m-%d', '%d.%m.%Y', '%m/%d/%Y'):
            try:
                dt = datetime.strptime(raw, fmt).date()
                break
            except ValueError:
                continue
        else:
            return raw

    locale = normalize_lang(lang)
    if locale == 'en':
        return dt.strftime('%m/%d/%Y')
    return dt.strftime('%d.%m.%Y')


def format_locale_number(value: int | float | None, lang: str | None = None, decimals: int = 1) -> str:
    """Форматирует число с учётом локали (запятая и пробел в ru, точка и запятая в en)."""
    if value is None:
        return '—'
    locale = normalize_lang(lang)
    if isinstance(value, int) and decimals == 0:
        formatted = f"{value:,}"
    else:
        formatted = f"{float(value):,.{decimals}f}"

    if locale == 'ru':
        return formatted.replace(',', ' ').replace('.', ',')
    return formatted