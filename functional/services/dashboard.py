from datetime import date, datetime, timedelta
from database.models import User, Project, ProjectMember, TaskAssignee


def get_dashboard_data(user_id):
    """Собирает всю статистику для главной страницы пользователя."""
    user = User.query.get(user_id)

    # Проекты пользователя
    owned = Project.query.filter_by(owner_id=user_id).all()
    member_of = [m.project for m in ProjectMember.query.filter_by(user_id=user_id).all()]
    all_projects = list(set(owned + member_of))

    # Задачи пользователя
    my_tasks = [ta.task for ta in TaskAssignee.query.filter_by(user_id=user_id).all()]

    # Расчеты
    today = date.today()
    stats = {
        'total': len(my_tasks),
        'done': sum(1 for t in my_tasks if t.status == 'Готово'),
        'overdue': sum(1 for t in my_tasks if t.status != 'Готово' and t.due_date and t.due_date < today),
        'today': sum(1 for t in my_tasks if t.status != 'Готово' and t.due_date == today)
    }

    # Сегодня делаю
    tasks_today_list = [t for t in my_tasks if t.status != 'Готово' and t.due_date and t.due_date <= today]

    # Мои проекты
    projects_data = []
    for p in all_projects:
        p_tasks = p.tasks
        p_done = sum(1 for t in p_tasks if t.status == 'Готово')
        role = "владелец" if p.owner_id == user_id else "участник"
        projects_data.append({
            'name': p.name,
            'color': p.color_class or 'cat-1',
            'done': p_done,
            'total': len(p_tasks),
            'role': role
        })

    # Ближайшие задачи
    next_week = today + timedelta(days=7)
    upcoming_tasks = [t for t in my_tasks if t.status != 'Готово' and t.due_date and today <= t.due_date <= next_week]
    upcoming_tasks.sort(key=lambda x: x.due_date)

    # Приветствие
    current_hour = datetime.now().hour
    if current_hour < 12:
        greeting = "Доброе утро"
    elif current_hour < 18:
        greeting = "Добрый день"
    else:
        greeting = "Добрый вечер"

    return {
        'user_name': user.display_name if user.display_name else user.username,
        'greeting': greeting,
        'today_str': today.strftime("%d.%m.%Y"),
        'stats': stats,
        'projects': projects_data,
        'tasks_today': tasks_today_list,
        'upcoming_tasks': upcoming_tasks,
        'has_projects': len(all_projects) > 0
    }