from pathlib import Path

from functional.services.serialization import (
    EXPORTS_DIR,
    build_tasks_snapshot,
    from_binary_bytes,
    from_json_str,
    from_xml_str,
    to_binary_bytes,
    to_json_str,
    to_xml_str,
)


def export_all_tasks_to_json() -> str:
    """Сохраняет JSON-резервную копию задач в папку экспортов и возвращает путь к файлу."""
    EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
    payload = build_tasks_snapshot(user_id=None)
    target = EXPORTS_DIR / 'tasks_backup.json'
    target.write_text(to_json_str(payload), encoding='utf-8')
    return str(target)


def save_snapshot_file(
    user_id: int | None = None,
    fmt: str = 'json',
    filename: str = 'tasks_snapshot',
) -> Path:
    """Сохраняет сериализованный снимок задач в папку экспортов в формате json, xml или bin."""
    fmt_clean = (fmt or 'json').strip().lower()
    EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
    payload = build_tasks_snapshot(user_id=user_id)

    if fmt_clean == 'json':
        target = EXPORTS_DIR / f'{filename}.json'
        target.write_text(to_json_str(payload), encoding='utf-8')
        return target
    if fmt_clean == 'xml':
        target = EXPORTS_DIR / f'{filename}.xml'
        target.write_text(to_xml_str(payload), encoding='utf-8')
        return target
    if fmt_clean in ('bin', 'binary'):
        target = EXPORTS_DIR / f'{filename}.bin'
        target.write_bytes(to_binary_bytes(payload))
        return target
    raise ValueError(f'Неподдерживаемый формат снапшота: {fmt}')


def load_snapshot_file(file_path: str | Path, trusted_source: bool = False) -> dict:
    """Загружает и десериализует файл снапшота (.json, .xml, .bin)."""
    path = Path(file_path)
    ext = path.suffix.lower()

    if ext == '.json':
        return from_json_str(path.read_text(encoding='utf-8'))
    if ext == '.xml':
        return from_xml_str(path.read_text(encoding='utf-8'))
    if ext in ('.bin', '.dat'):
        return from_binary_bytes(path.read_bytes(), trusted_source=trusted_source)
    raise ValueError(f'Неподдерживаемое расширение файла: {path.suffix}')