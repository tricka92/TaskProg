import json
from pathlib import Path

from database.models import Task
from functional.services.serialization import (
    EXPORTS_DIR,
    build_tasks_snapshot,
    to_json_str,
    from_json_str,
    to_xml_str,
    from_xml_str,
    to_binary_bytes,
    from_binary_bytes,
)


def export_all_tasks_to_json():
    """Базовый бэкап задач в корень/рабочую директорию для обратной совместимости."""
    tasks = Task.query.all()
    data = [{'id': t.id, 'title': t.title, 'status': t.status, 'project_id': t.project_id} for t in tasks]
    filename = 'tasks_backup.json'
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
    return filename


def save_snapshot_file(user_id: int | None = None, fmt: str = 'json', filename: str = 'tasks_snapshot') -> Path:
    """Сохраняет сериализованный снимок задач в instance/exports/ в формате json, xml или bin."""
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