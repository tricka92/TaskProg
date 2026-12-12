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
from database.models import ReportLog
from functional.helpers import login_required, NAV_ITEMS
from functional.services.project import get_user_projects
from functional.services.report import (
    REPORT_TYPES,
    REPORT_FORMATS,
    parse_report_date,
    generate_report_file,
    create_report_log,
    get_recent_report_logs,
)

reports_bp = Blueprint('reports', __name__)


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
        flash('Некорректный формат даты периода.', 'error')
        return redirect(url_for('reports.reports_page'))

    if period_from and period_to and period_from > period_to:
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
    except (ValueError, PermissionError) as exc:
        flash(str(exc), 'error')
        return redirect(url_for('reports.reports_page'))
    except Exception as exc:
        db.session.rollback()
        flash(f'Ошибка при формировании отчёта: {exc}', 'error')
        return redirect(url_for('reports.reports_page'))

    flash('Отчёт сформирован и сохранён в журнал.', 'success')
    return send_file(file_path, as_attachment=True, download_name=file_path.name)


@reports_bp.route('/reports/<int:report_id>/download', methods=['GET'])
@login_required
def download_report_log(report_id: int):
    entry = db.session.get(ReportLog, report_id)
    if not entry or not entry.file_path:
        abort(404)

    file_path = Path(entry.file_path)
    if not file_path.exists() or not file_path.is_file():
        flash('Файл отчёта не найден на диске.', 'error')
        return redirect(url_for('reports.reports_page'))

    return send_file(file_path, as_attachment=True, download_name=file_path.name)