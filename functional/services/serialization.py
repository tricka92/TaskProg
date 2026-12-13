import hashlib
import json
import pickle
import xml.etree.ElementTree as ET
from datetime import date, datetime
from pathlib import Path

from config import AppConfig
from database.models import Task

SCHEMA_VERSION = 1
BASE_DIR = Path(__file__).resolve().parents[2]
EXPORTS_DIR = Path(getattr(AppConfig, 'REPORTS_DIR', BASE_DIR / 'instance' / 'reports')).resolve().parent / 'exports'


def _serialize_date(value):
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    return value


def build_tasks_snapshot(user_id: int | None = None) -> dict:
    """Собирает сериализуемый снимок задач (для JSON, XML и бинарного формата)."""
    tasks = Task.query.all()
    items = []
    for t in tasks:
        if user_id is not None and t.project and t.project.owner_id != user_id:
            is_assignee = any(a.user_id == user_id for a in t.assignees)
            if not is_assignee:
                continue
        items.append({
            'id': t.id,
            'title': t.title,
            'description': t.description or '',
            'status': t.status,
            'priority': t.priority,
            'project_id': t.project_id,
            'due_date': _serialize_date(t.due_date),
            'completed_date': _serialize_date(t.completed_date),
            'estimated_hours': float(t.estimated_hours) if t.estimated_hours is not None else None,
        })
    return {
        'schema_version': SCHEMA_VERSION,
        'exported_at': datetime.now().isoformat(),
        'count': len(items),
        'tasks': items,
    }


def to_json_str(payload: dict) -> str:
    return json.dumps(payload, ensure_ascii=False, indent=2)


def from_json_str(raw_text: str) -> dict:
    data = json.loads(raw_text)
    if not isinstance(data, dict) or data.get('schema_version') != SCHEMA_VERSION:
        raise ValueError('Несовместимая или некорректная версия схемы JSON.')
    return data


def to_xml_str(payload: dict) -> str:
    root = ET.Element('snapshot', attrib={
        'schema_version': str(payload.get('schema_version', SCHEMA_VERSION)),
        'exported_at': str(payload.get('exported_at', '')),
    })
    tasks_el = ET.SubElement(root, 'tasks')
    for item in payload.get('tasks', []):
        t_el = ET.SubElement(tasks_el, 'task', attrib={'id': str(item.get('id', ''))})
        for key in (
            'title',
            'description',
            'status',
            'priority',
            'project_id',
            'due_date',
            'completed_date',
            'estimated_hours',
        ):
            sub = ET.SubElement(t_el, key)
            val = item.get(key)
            sub.text = '' if val is None else str(val)
    return ET.tostring(root, encoding='unicode')


def from_xml_str(raw_text: str) -> dict:
    root = ET.fromstring(raw_text)
    version = int(root.attrib.get('schema_version', '0'))
    if version != SCHEMA_VERSION:
        raise ValueError('Несовместимая версия схемы XML.')
    tasks = []
    for t_el in root.findall('./tasks/task'):
        raw_hours = t_el.findtext('estimated_hours')
        tasks.append({
            'id': int(t_el.attrib['id']) if t_el.attrib.get('id', '').isdigit() else None,
            'title': t_el.findtext('title') or '',
            'description': t_el.findtext('description') or '',
            'status': t_el.findtext('status') or 'Новая',
            'priority': int(t_el.findtext('priority')) if (t_el.findtext('priority') or '').isdigit() else 2,
            'project_id': int(t_el.findtext('project_id')) if (t_el.findtext('project_id') or '').isdigit() else None,
            'due_date': t_el.findtext('due_date') or None,
            'completed_date': t_el.findtext('completed_date') or None,
            'estimated_hours': float(raw_hours) if raw_hours else None,
        })
    return {
        'schema_version': version,
        'exported_at': root.attrib.get('exported_at', ''),
        'count': len(tasks),
        'tasks': tasks,
    }


def to_binary_bytes(payload: dict) -> bytes:
    """Упаковывает словарь в бинарный контейнер с префиксом TPRG, версией и SHA-256."""
    raw_bytes = pickle.dumps(payload, protocol=pickle.HIGHEST_PROTOCOL)
    digest = hashlib.sha256(raw_bytes).digest()
    magic = b'TPRG'
    ver = bytes([SCHEMA_VERSION])
    return magic + ver + digest + raw_bytes


def from_binary_bytes(blob: bytes, trusted_source: bool = False) -> dict:
    """Десериализует бинарный контейнер только из доверенного источника с проверкой SHA-256."""
    if not trusted_source:
        raise PermissionError('Десериализация бинарных данных разрешена только из доверенного источника.')
    if not isinstance(blob, (bytes, bytearray)) or len(blob) < 37:
        raise ValueError('Повреждён или слишком короткий бинарный файл.')
    if blob[:4] != b'TPRG':
        raise ValueError('Неверный заголовок бинарного файла.')
    ver = blob[4]
    if ver != SCHEMA_VERSION:
        raise ValueError('Несовместимая версия бинарного формата.')
    digest = blob[5:37]
    raw_bytes = blob[37:]
    if hashlib.sha256(raw_bytes).digest() != digest:
        raise ValueError('Нарушена контрольная сумма бинарных данных.')
    data = pickle.loads(raw_bytes)
    if not isinstance(data, dict):
        raise ValueError('Некорректная структура десериализованных данных.')
    return data