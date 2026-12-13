from pathlib import Path
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
    send_file,
    abort,
)
from database.db_config import db
from database.models import Project, ReportLog
from functional.helpers import login_required, NAV_ITEMS
from functional.services.project import get_user_projects
from functional.services.report import (
    REPORT_TYPES,
    REPORT_FORMATS,
    parse_report_date,
    build_report_payload,
    generate_report_file,
    create_report_log,
    get_recent_report_logs,
    import_tasks_from_file,
)
from functional.utils.logger import log_audit_event, get_app_logger

reports_bp = Blueprint('reports', __name__)
logger = get_app_logger('routes.report')


@reports_bp.route('/reports', methods=['GET'])
@login_required
def reports_page():
    user_id = session.get('user_id')
    projects = get_user_projects(user_id)
    logs = get_recent_report_logs(limit=30)
    return render_template(
        'reports.html',
        nav_items=NAV_ITEMS,
        active='reports',
        projects=projects,
        report_types=REPORT_TYPES,
        report_formats=REPORT_FORMATS,
        logs=logs,
    )


@reports_bp.route('/reports/generate', methods=['POST'])
@login_required
def generate_report_route():
    user_id = session.get('user_id')
    report_type = (request.form.get('report_type') or '').strip()
    file_format = (request.form.get('file_format') or 'docx').strip().lower()
    project_id_raw = request.form.get('project_id') or None
    period_from_raw = request.form.get('period_from') or ''
    period_to_raw = request.form.get('period_to') or ''

    try:
        period_from = parse_report_date(period_from_raw)
        period_to = parse_report_date(period_to_raw)
    except ValueError:
        log_audit_event(
            'report_generate',
            user_id=user_id,
            status='ERROR',
            details='invalid period date format',
        )
        flash('Некорректный формат даты периода.', 'error')
        return redirect(url_for('reports.reports_page'))

    if period_from and period_to and period_from > period_to:
        log_audit_event(
            'report_generate',
            user_id=user_id,
            status='ERROR',
            details='period_from greater than period_to',
        )
        flash('Дата начала периода не может быть позже даты окончания.', 'error')
        return redirect(url_for('reports.reports_page'))

    try:
        file_path, _payload = generate_report_file(
            user_id=user_id,
            report_type=report_type,
            file_format=file_format,
            project_id=project_id_raw,
            period_from=period_from,
            period_to=period_to,
        )
        create_report_log(
            report_type=report_type,
            file_format=file_format,
            file_path=str(file_path),
            project_id=project_id_raw if report_type == 'project' else None,
            period_from=period_from,
            period_to=period_to,
        )
        log_audit_event(
            'report_generate',
            user_id=user_id,
            status='OK',
            details=f"type={report_type}, format={file_format}, project_id={project_id_raw or 'none'}",
        )
    except (ValueError, PermissionError) as exc:
        logger.warning("Report generation rejected for user_id=%s: %s", user_id, exc)
        log_audit_event(
            'report_generate',
            user_id=user_id,
            status='ERROR',
            details=f"type={report_type}, error={exc}",
        )
        flash(str(exc), 'error')
        return redirect(url_for('reports.reports_page'))
    except Exception as exc:
        db.session.rollback()
        logger.exception("Unexpected error while generating report for user_id=%s", user_id)
        log_audit_event(
            'report_generate',
            user_id=user_id,
            status='ERROR',
            details=f"type={report_type}, error={exc}",
        )
        flash(f'Ошибка при формировании отчёта: {exc}', 'error')
        return redirect(url_for('reports.reports_page'))

    flash('Отчёт сформирован и сохранён в журнал.', 'success')
    return send_file(file_path, as_attachment=True, download_name=file_path.name)


@reports_bp.route('/reports/import', methods=['POST'])
@login_required
def import_tasks_report_route():
    user_id = session.get('user_id')
    project_id_raw = request.form.get('project_id')
    uploaded = request.files.get('import_file')

    if not project_id_raw:
        flash('Выберите проект для импорта задач.', 'error')
        return redirect(url_for('reports.reports_page'))

    try:
        project_id_int = int(project_id_raw)
    except (ValueError, TypeError):
        flash('Некорректный идентификатор проекта.', 'error')
        return redirect(url_for('reports.reports_page'))

    project = db.session.get(Project, project_id_int)
    if not project:
        flash('Проект не найден.', 'error')
        return redirect(url_for('reports.reports_page'))

    if not uploaded or not uploaded.filename:
        flash('Выберите файл .xlsx или .docx для загрузки.', 'error')
        return redirect(url_for('reports.reports_page'))

    try:
        result = import_tasks_from_file(uploaded, project=project, actor_user_id=user_id)
        log_audit_event(
            'tasks_import',
            user_id=user_id,
            status='OK',
            details=(
                f"project_id={project.id}, file={uploaded.filename}, "
                f"imported={result['imported']}, errors={len(result['errors'])}"
            ),
        )
    except (ValueError, PermissionError) as exc:
        logger.warning("Task import rejected for user_id=%s, project_id=%s: %s", user_id, project.id, exc)
        log_audit_event(
            'tasks_import',
            user_id=user_id,
            status='ERROR',
            details=f"project_id={project.id}, error={exc}",
        )
        flash(str(exc), 'error')
        return redirect(url_for('reports.reports_page'))
    except Exception as exc:
        db.session.rollback()
        logger.exception("Unexpected error during task import for user_id=%s, project_id=%s", user_id, project.id)
        log_audit_event(
            'tasks_import',
            user_id=user_id,
            status='ERROR',
            details=f"project_id={project.id}, error={exc}",
        )
        flash(f'Ошибка при импорте файла: {exc}', 'error')
        return redirect(url_for('reports.reports_page'))

    if result['imported']:
        flash(f"Импортировано задач: {result['imported']} (проект «{project.name}»).", 'success')
    for err in result['errors'][:5]:
        flash(err, 'error')
    if not result['imported'] and not result['errors']:
        flash('Не удалось импортировать ни одной задачи.', 'error')

    return redirect(url_for('reports.reports_page'))


@reports_bp.route('/reports/<int:report_id>/download', methods=['GET'])
@login_required
def download_report_log(report_id: int):
    entry = db.session.get(ReportLog, report_id)
    if not entry or not entry.file_path:
        abort(404)

    file_path = Path(entry.file_path)
    if not file_path.exists() or not file_path.is_file():
        logger.warning("Report file missing on disk for report_id=%s: %s", report_id, file_path)
        log_audit_event(
            'report_download',
            user_id=session.get('user_id'),
            status='ERROR',
            details=f"report_id={report_id}, missing_file={file_path}",
        )
        flash('Файл отчёта не найден на диске.', 'error')
        return redirect(url_for('reports.reports_page'))

    log_audit_event(
        'report_download',
        user_id=session.get('user_id'),
        status='OK',
        details=f"report_id={report_id}, file={file_path.name}",
    )
    return send_file(file_path, as_attachment=True, download_name=file_path.name)


@reports_bp.route('/reports/print', methods=['GET'])
@login_required
def print_report_page():
    user_id = session.get('user_id')
    report_type = (request.args.get('report_type') or 'summary').strip()
    project_id_raw = request.args.get('project_id') or None
    period_from_raw = request.args.get('period_from') or ''
    period_to_raw = request.args.get('period_to') or ''

    try:
        period_from = parse_report_date(period_from_raw)
        period_to = parse_report_date(period_to_raw)
        payload = build_report_payload(
            user_id=user_id,
            report_type=report_type,
            project_id=project_id_raw,
            period_from=period_from,
            period_to=period_to,
        )
    except (ValueError, PermissionError) as exc:
        logger.warning("Print report rejected for user_id=%s: %s", user_id, exc)
        log_audit_event(
            'report_print',
            user_id=user_id,
            status='ERROR',
            details=f"type={report_type}, error={exc}",
        )
        flash(str(exc), 'error')
        return redirect(url_for('reports.reports_page'))

    log_audit_event(
        'report_print',
        user_id=user_id,
        status='OK',
        details=f"type={report_type}, project_id={project_id_raw or 'none'}",
    )
    return render_template(
        'print_report.html',
        nav_items=NAV_ITEMS,
        active='reports',
        payload=payload,
        period_from=period_from,
        period_to=period_to,
        auto_print=request.args.get('autoprint') == '1',
    )