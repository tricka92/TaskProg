import re

def clean_text(text: str) -> str:
    """Удаляет лишние пробелы и спецсимволы из текста."""
    if not text:
        return ""
    text = re.sub(r'[^\w\s\.\-\!]', '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text