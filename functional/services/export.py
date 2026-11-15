import json
from database.models import Task

def export_all_tasks_to_json():
    """Выгружает все задачи в JSON файл и возвращает имя файла."""
    tasks = Task.query.all()
    data = [{'id': t.id, 'title': t.title, 'status': t.status, 'project_id': t.project_id} for t in tasks]
    filename = "tasks_backup.json"
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
    return filename