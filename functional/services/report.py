import os
import re
from datetime import datetime, date
from pathlib import Path

from docx import Document
from openpyxl import Workbook, load_workbook
from openpyxl.utils import get_column_letter
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer

from database.db_config import db
from database.models import Project, ProjectMember, Task, TaskAssignee, ReportLog
from functional.services.project import get_user_projects
from functional.services.task import create_new_task
from functional.utils.text_utils import normalize_spaces
from functional.validators.task_validator import validate_task_data


BASE_DIR = Path(__file__).resolve().parents[2]
REPORTS_DIR = BASE_DIR / 'instance' / 'reports'

REPORT_TYPES = {
    'project': 'Отчёт по проекту',
    'my_tasks': 'Отчёт по моим задачам',
    'summary': 'Сводный отчёт по проектам и срокам',
}

REPORT_FORMATS = ('docx', 'xlsx', 'pdf')


def parse_report_date(value: str):
    if not value:
        return None
    return datetime.strptime(value.strip(), '%Y-%m-%d').date()


def _in_period(task: Task, period_from, period_to) -> bool:
    """Фильтр по периоду: смотрим due_date и completed_date."""
    if not period_from and not period_to:
        return True
    candidate_dates = [d for d in (task.due_date, task.completed_date) if d is not None]
    if not candidate_dates:
        return False
    for d in candidate_dates:
        if period_from and d < period_from:
            continue
        if period_to and d > period_to:
            continue
        return True
    return False


def _user_can_view_project(user_id: int, project: Project) -> bool:
    if project.owner_id == user_id:
        return True
    return ProjectMember.query.filter_by(project_id=project.id, user_id=user_id).first() is not None


def build_report_payload(user_id: int, report_type: str, project_id=None, period_from=None, period_to=None):
    """Формирует заголовки, сводку и строки таблицы для выбранного типа отчёта."""
    today = date.today()

    if report_type == 'project':
        if not project_id:
            raise ValueError('Для отчёта по проекту выберите проект.')
        project = db.session.get(Project, int(project_id))
        if not project or not _user_can_view_project(user_id, project):
            raise PermissionError('Нет доступа к выбранному проекту.')

        tasks = [t for t in project.tasks if _in_period(t, period_from, period_to)]
        done_cnt = sum(1 for t in tasks if t.status == 'Готово')
        overdue_cnt = sum(1 for t in tasks if t.status != 'Готово' and t.due_date and t.due_date < today)
        total_hours = round(sum(float(t.estimated_hours or 0) for t in tasks), 1)

        rows = []
        for t in tasks:
            assignees = ', '.join(
                (a.user.display_name or a.user.username)
                for a in t.assignees
                if a.user is not None
            ) or 'Не назначен'
            rows.append([
                t.title,
                t.status or '',
                str(t.priority or ''),
                assignees,
                t.due_date.strftime('%d.%m.%Y') if t.due_date else '—',
                str(float(t.estimated_hours)) if t.estimated_hours is not None else '—',
            ])

        return {
            'title': f'Отчёт по проекту: {project.name}',
            'subtitle': project.description or 'Описание отсутствует',
            'project': project,
            'metrics': [
                ('Всего задач', len(tasks)),
                ('Выполнено', done_cnt),
                ('Просрочено', overdue_cnt),
                ('Оценка часов', total_hours),
            ],
            'headers': ['Задача', 'Статус', 'Приоритет', 'Исполнители', 'Срок', 'Часы'],
            'rows': rows,
        }

    if report_type == 'my_tasks':
        assigned_rows = (
            Task.query
            .join(TaskAssignee, TaskAssignee.task_id == Task.id)
            .filter(TaskAssignee.user_id == user_id)
            .all()
        )
        tasks = [t for t in assigned_rows if _in_period(t, period_from, period_to)]
        done_cnt = sum(1 for t in tasks if t.status == 'Готово')
        overdue_cnt = sum(1 for t in tasks if t.status != 'Готово' and t.due_date and t.due_date < today)
        total_hours = round(sum(float(t.estimated_hours or 0) for t in tasks), 1)

        rows = [
            [
                t.title,
                t.project.name if t.project else '—',
                t.status or '',
                t.due_date.strftime('%d.%m.%Y') if t.due_date else '—',
                t.completed_date.strftime('%d.%m.%Y') if t.completed_date else '—',
                str(float(t.estimated_hours)) if t.estimated_hours is not None else '—',
            ]
            for t in tasks
        ]

        return {
            'title': 'Отчёт по моим задачам',
            'subtitle': 'Задачи, где вы назначены исполнителем',
            'project': None,
            'metrics': [
                ('Всего задач', len(tasks)),
                ('Выполнено', done_cnt),
                ('Просрочено', overdue_cnt),
                ('Оценка часов', total_hours),
            ],
            'headers': ['Задача', 'Проект', 'Статус', 'Срок', 'Дата выполнения', 'Часы'],
            'rows': rows,
        }

    if report_type == 'summary':
        projects = get_user_projects(user_id)
        rows = []
        total_tasks = 0
        total_done = 0
        total_overdue = 0

        for p in projects:
            p_tasks = [t for t in p.tasks if _in_period(t, period_from, period_to)]
            done = sum(1 for t in p_tasks if t.status == 'Готово')
            overdue = sum(1 for t in p_tasks if t.status != 'Готово' and t.due_date and t.due_date < today)
            hours = round(sum(float(t.estimated_hours or 0) for t in p_tasks), 1)

            total_tasks += len(p_tasks)
            total_done += done
            total_overdue += overdue

            rows.append([
                p.name,
                'владелец' if p.owner_id == user_id else 'участник',
                str(len(p_tasks)),
                str(done),
                str(overdue),
                str(hours),
            ])

        return {
            'title': 'Сводный отчёт по проектам и срокам',
            'subtitle': 'Сводка по доступным проектам за выбранный период',
            'project': None,
            'metrics': [
                ('Проектов', len(projects)),
                ('Всего задач', total_tasks),
                ('Выполнено', total_done),
                ('Просрочено', total_overdue),
            ],
            'headers': ['Проект', 'Роль', 'Задач', 'Выполнено', 'Просрочено', 'Часы'],
            'rows': rows,
        }

    raise ValueError('Неизвестный тип отчёта.')


def _safe_slug(text: str) -> str:
    cleaned = re.sub(r'[^A-Za-z0-9_-]+', '_', (text or '').strip())
    return cleaned.strip('_') or 'report'


def _build_output_path(report_type: str, file_format: str, period_from=None, period_to=None) -> Path:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime('%Y%m%d_%H%M%S')
    period_part = ''
    if period_from or period_to:
        p_from = period_from.strftime('%Y%m%d') if period_from else 'start'
        p_to = period_to.strftime('%Y%m%d') if period_to else 'end'
        period_part = f'_{p_from}-{p_to}'
    filename = f"{_safe_slug(report_type)}{period_part}_{ts}.{file_format.lower()}"
    return REPORTS_DIR / filename


def _write_docx(payload: dict, output_path: Path, period_from=None, period_to=None) -> None:
    doc = Document()
    doc.add_heading(payload['title'], level=1)
    doc.add_paragraph(payload['subtitle'])

    if period_from or period_to:
        p_from = period_from.strftime('%d.%m.%Y') if period_from else 'начала'
        p_to = period_to.strftime('%d.%m.%Y') if period_to else 'текущего момента'
        doc.add_paragraph(f"Период: с {p_from} по {p_to}")

    metrics = payload.get('metrics') or []
    if metrics:
        doc.add_paragraph("Сводка: " + " | ".join(f"{label}: {val}" for label, val in metrics))

    headers = payload.get('headers') or []
    rows = payload.get('rows') or []

    if headers:
        table = doc.add_table(rows=1 + len(rows), cols=len(headers))
        table.style = 'Table Grid'
        for col_idx, h in enumerate(headers):
            table.rows[0].cells[col_idx].text = str(h)
        for row_idx, r in enumerate(rows, start=1):
            for col_idx, val in enumerate(r):
                table.rows[row_idx].cells[col_idx].text = str(val)

    doc.save(str(output_path))


def _write_xlsx(payload: dict, output_path: Path, period_from=None, period_to=None) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Отчёт"

    ws.append([payload['title']])
    ws.append([payload['subtitle']])
    if period_from or period_to:
        p_from = period_from.strftime('%d.%m.%Y') if period_from else 'начала'
        p_to = period_to.strftime('%d.%m.%Y') if period_to else 'текущего момента'
        ws.append([f"Период: с {p_from} по {p_to}"])

    metrics = payload.get('metrics') or []
    if metrics:
        ws.append([])
        ws.append([label for label, _ in metrics])
        ws.append([val for _, val in metrics])

    headers = payload.get('headers') or []
    rows = payload.get('rows') or []
    if headers:
        ws.append([])
        ws.append(headers)
        for r in rows:
            ws.append(r)

        for col_idx in range(1, len(headers) + 1):
            col_letter = get_column_letter(col_idx)
            max_len = len(str(headers[col_idx - 1]))
            for r in rows:
                if col_idx - 1 < len(r):
                    max_len = max(max_len, len(str(r[col_idx - 1])))
            ws.column_dimensions[col_letter].width = min(max_len + 4, 45)

    wb.save(str(output_path))


def _find_cyrillic_ttf() -> str | None:
    candidates = [
        r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\calibri.ttf",
        r"C:\Windows\Fonts\DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return None


def _write_pdf(payload: dict, output_path: Path, period_from=None, period_to=None) -> None:
    font_name = "Helvetica"
    ttf_path = _find_cyrillic_ttf()
    if ttf_path:
        font_name = "AppCyrFont"
        if font_name not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(font_name, ttf_path))

    doc = SimpleDocTemplate(str(output_path), pagesize=landscape(A4))
    styles = getSampleStyleSheet()
    title_style = styles["Title"].clone("ReportTitle")
    title_style.fontName = font_name
    normal_style = styles["Normal"].clone("ReportBody")
    normal_style.fontName = font_name

    elements = [
        Paragraph(str(payload['title']), title_style),
        Paragraph(str(payload['subtitle']), normal_style),
        Spacer(1, 8),
    ]

    if period_from or period_to:
        p_from = period_from.strftime('%d.%m.%Y') if period_from else 'начала'
        p_to = period_to.strftime('%d.%m.%Y') if period_to else 'текущего момента'
        elements.append(Paragraph(f"Период: с {p_from} по {p_to}", normal_style))
        elements.append(Spacer(1, 6))

    metrics = payload.get('metrics') or []
    if metrics:
        summary_line = "  |  ".join(f"{label}: {val}" for label, val in metrics)
        elements.append(Paragraph(f"Сводка: {summary_line}", normal_style))
        elements.append(Spacer(1, 12))

    headers = payload.get('headers') or []
    rows = payload.get('rows') or []
    if headers:
        table_data = [[str(h) for h in headers]] + [[str(c) for c in r] for r in rows]
        tbl = Table(table_data, repeatRows=1)
        tbl.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), font_name),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dfe1e6")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#172b4d")),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#c1c7d0")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        elements.append(tbl)

    doc.build(elements)


def generate_report_file(
    user_id: int,
    report_type: str,
    file_format: str,
    project_id=None,
    period_from=None,
    period_to=None,
) -> tuple[Path, dict]:
    """Собирает данные отчёта, генерирует файл (.docx / .xlsx / .pdf) и возвращает (path, payload)."""
    fmt = (file_format or '').strip().lower()
    if fmt not in REPORT_FORMATS:
        raise ValueError(f"Неподдерживаемый формат отчёта: {file_format}")

    payload = build_report_payload(
        user_id=user_id,
        report_type=report_type,
        project_id=project_id,
        period_from=period_from,
        period_to=period_to,
    )
    output_path = _build_output_path(report_type, fmt, period_from, period_to)

    if fmt == 'docx':
        _write_docx(payload, output_path, period_from, period_to)
    elif fmt == 'xlsx':
        _write_xlsx(payload, output_path, period_from, period_to)
    elif fmt == 'pdf':
        _write_pdf(payload, output_path, period_from, period_to)

    return output_path, payload


def create_report_log(
    report_type: str,
    file_format: str,
    file_path: str,
    project_id=None,
    period_from=None,
    period_to=None,
) -> ReportLog:
    entry = ReportLog(
        report_type=report_type,
        project_id=int(project_id) if project_id else None,
        period_from=period_from,
        period_to=period_to,
        file_format=file_format.lower(),
        file_path=str(Path(file_path)),
    )
    db.session.add(entry)
    db.session.commit()
    return entry


def get_recent_report_logs(limit: int = 30):
    return ReportLog.query.order_by(ReportLog.created_at.desc(), ReportLog.id.desc()).limit(limit).all()


def _parse_task_rows_from_xlsx(file_stream) -> list[dict]:
    """Читает строки задач из первого листа .xlsx (Название, Описание, Статус, Приоритет, Срок, Часы)."""
    wb_in = load_workbook(file_stream, data_only=True)
    ws = wb_in.active

    parsed = []
    headers_seen = False
    for row_idx, row in enumerate(ws.iter_rows(values_only=True), start=1):
        if not row or all(cell is None or str(cell).strip() == '' for cell in row):
            continue
        first_cell = str(row[0] or '').strip().lower()
        if not headers_seen and first_cell in ('название', 'title', 'задача'):
            headers_seen = True
            continue
        headers_seen = True

        parsed.append({
            'row_num': row_idx,
            'title': normalize_spaces(str(row[0] or '')),
            'description': normalize_spaces(str(row[1] or '')) if len(row) > 1 and row[1] is not None else '',
            'status': str(row[2] or 'Новая').strip() if len(row) > 2 and row[2] is not None else 'Новая',
            'priority': row[3] if len(row) > 3 and row[3] not in (None, '') else 2,
            'due_date_str': str(row[4]).strip() if len(row) > 4 and row[4] is not None else '',
            'estimated_hours': row[5] if len(row) > 5 and row[5] not in (None, '') else '',
        })
    return parsed


def _parse_task_rows_from_docx(file_stream) -> list[dict]:
    """Читает строки задач из первой таблицы .docx (Название, Описание, Статус, Приоритет, Срок, Часы)."""
    doc = Document(file_stream)
    if not doc.tables:
        raise ValueError('В документе Word (.docx) не найдена таблица с задачами.')

    table = doc.tables[0]
    parsed = []
    for idx, row in enumerate(table.rows, start=1):
        cells = [normalize_spaces(c.text) for c in row.cells]
        if not cells or all(c == '' for c in cells):
            continue
        if idx == 1 and cells[0].lower() in ('название', 'title', 'задача'):
            continue

        parsed.append({
            'row_num': idx,
            'title': cells[0] if len(cells) > 0 else '',
            'description': cells[1] if len(cells) > 1 else '',
            'status': cells[2] if len(cells) > 2 and cells[2] else 'Новая',
            'priority': cells[3] if len(cells) > 3 and cells[3] else 2,
            'due_date_str': cells[4] if len(cells) > 4 else '',
            'estimated_hours': cells[5] if len(cells) > 5 and cells[5] else '',
        })
    return parsed


def import_tasks_from_file(file_storage, project: Project, actor_user_id: int) -> dict:
    """Валидирует и импортирует задачи из .xlsx или .docx в проект владельца."""
    if project.owner_id != actor_user_id:
        raise PermissionError('Только владелец проекта может импортировать задачи в проект.')

    filename = (file_storage.filename or '').lower()
    if filename.endswith('.xlsx'):
        raw_rows = _parse_task_rows_from_xlsx(file_storage.stream)
    elif filename.endswith('.docx'):
        raw_rows = _parse_task_rows_from_docx(file_storage.stream)
    else:
        raise ValueError('Поддерживаются только файлы форматов .xlsx и .docx.')

    if not raw_rows:
        raise ValueError('Файл не содержит данных для импорта.')

    imported_count = 0
    errors = []

    for item in raw_rows:
        desc_to_check = item['description'] or item['title']
        v_errors = validate_task_data(
            title=item['title'],
            description=desc_to_check,
            status=item['status'],
            priority=item['priority'],
            due_date_str=item['due_date_str'],
            estimated_hours=item['estimated_hours'],
        )
        if v_errors:
            first_err = list(v_errors.values())[0]
            errors.append(f"Строка {item['row_num']}: {first_err}")
            continue

        clean_priority = (
            int(float(item['priority']))
            if isinstance(item['priority'], (int, float))
            else int(str(item['priority']).strip())
        )
        clean_hours = (
            str(item['estimated_hours']).strip().replace(',', '.')
            if item['estimated_hours'] != ''
            else None
        )

        create_new_task(
            project_id=project.id,
            title=item['title'],
            description=desc_to_check,
            status=item['status'],
            priority=clean_priority,
            due_date_str=item['due_date_str'] or None,
            estimated_hours=clean_hours,
            assignee_ids=[actor_user_id],
        )
        imported_count += 1

    return {
        'imported': imported_count,
        'errors': errors,
    }