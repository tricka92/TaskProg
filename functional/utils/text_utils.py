import re

def clean_text(text: str) -> str:
    """Удаляет лишние пробелы и спецсимволы из текста."""
    if not text:
        return ""
    text = re.sub(r'[^\w\s\.\-\!]', '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def normalize_spaces(text: str) -> str:
    """Убирает лишние пробелы, сохраняя знаки препинания и переносы строк."""
    if not text:
        return ""
    text = re.sub(r'[ \t]+', ' ', text)
    return text.strip()