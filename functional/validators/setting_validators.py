from config import AppConfig
from functional.utils.i18n import normalize_lang
from functional.utils.text_utils import normalize_spaces


def validate_and_parse_settings(form_data: dict, current_lang: str = 'ru') -> tuple[dict, dict]:
    """Валидирует данные формы /settings и возвращает (cleaned_data, errors_by_field)."""
    errors: dict[str, str] = {}

    display_name = normalize_spaces(form_data.get('display_name', ''))
    if len(display_name) > 50:
        errors['display_name'] = 'settings.err_display_name_len'

    language = normalize_lang(form_data.get('language') or current_lang or AppConfig.DEFAULT_LANGUAGE)

    raw_hours = str(form_data.get('max_hours_per_day', '')).strip().replace(',', '.')
    try:
        max_hours = round(float(raw_hours), 1)
        if not (0.5 <= max_hours <= 24.0):
            errors['max_hours_per_day'] = 'settings.err_hours_range'
    except (ValueError, TypeError):
        max_hours = float(AppConfig.MAX_HOURS_PER_DAY)
        errors['max_hours_per_day'] = 'settings.err_hours_range'

    raw_tasks = str(form_data.get('max_tasks_per_day', '')).strip()
    try:
        max_tasks = int(raw_tasks)
        if not (1 <= max_tasks <= 20):
            errors['max_tasks_per_day'] = 'settings.err_tasks_range'
    except (ValueError, TypeError):
        max_tasks = int(AppConfig.MAX_TASKS_PER_DAY)
        errors['max_tasks_per_day'] = 'settings.err_tasks_range'

    cleaned = {
        'display_name': display_name or None,
        'language': language,
        'max_hours_per_day': max_hours,
        'max_tasks_per_day': max_tasks,
    }
    return cleaned, errors