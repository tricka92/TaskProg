from datetime import datetime
from database.db_config import db


class User(db.Model):
    __tablename__ = 'Users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), unique=True, nullable=False)
    display_name = db.Column(db.String(50), nullable=True)
    password_hash = db.Column(db.String(255), nullable=False)
    language = db.Column(db.String(5), default='ru')
    created_at = db.Column(db.DateTime, default=datetime.now)

    projects_owned = db.relationship('Project', backref='owner', lazy=True)


class ProjectMember(db.Model):
    __tablename__ = 'ProjectMembers'

    project_id = db.Column(db.Integer, db.ForeignKey('Projects.id'), primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('Users.id'), primary_key=True)
    role = db.Column(db.String(20), default='участник')
    joined_at = db.Column(db.DateTime, default=datetime.now)

    user = db.relationship('User', backref='project_memberships')


class Project(db.Model):
    __tablename__ = 'Projects'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String, nullable=True)
    # Legacy-поля схемы БД (сохранены для совместимости, в новой логике не используются)
    semester_id = db.Column(db.Integer, nullable=True)
    color_class = db.Column(db.String(10), nullable=True)
    deadline = db.Column(db.Date, nullable=True)
    owner_id = db.Column(db.Integer, db.ForeignKey('Users.id'), nullable=True)
    access_code = db.Column(db.String(10), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.now)

    tasks = db.relationship(
        'Task',
        backref='project',
        lazy=True,
        cascade='all, delete-orphan',
    )
    members = db.relationship(
        'ProjectMember',
        backref='project',
        lazy=True,
        cascade='all, delete-orphan',
    )


class TaskAssignee(db.Model):
    __tablename__ = 'TaskAssignees'

    task_id = db.Column(db.Integer, db.ForeignKey('Tasks.id'), primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('Users.id'), primary_key=True)
    assigned_at = db.Column(db.DateTime, default=datetime.now)

    user = db.relationship('User', backref='task_assignments')


class Task(db.Model):
    __tablename__ = 'Tasks'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(50), default='Новая')
    project_id = db.Column(db.Integer, db.ForeignKey('Projects.id'))
    # Legacy-поля схемы БД (сохранены для совместимости)
    lab_number = db.Column(db.Integer, nullable=True)
    description = db.Column(db.String, nullable=True)
    estimated_hours = db.Column(db.Numeric(4, 1), nullable=True)
    due_date = db.Column(db.Date, nullable=True)
    completed_date = db.Column(db.Date, nullable=True)
    priority = db.Column(db.SmallInteger, default=2)
    # Исполнители задачи хранятся в таблице TaskAssignees; assignee_id оставлен для совместимости
    assignee_id = db.Column(db.Integer, db.ForeignKey('Users.id'), nullable=True)

    assignee = db.relationship('User', foreign_keys=[assignee_id], backref='assigned_tasks')
    assignees = db.relationship(
        'TaskAssignee',
        backref='task',
        lazy=True,
        cascade='all, delete-orphan',
    )


class ReportLog(db.Model):
    __tablename__ = 'ReportsLog'

    id = db.Column(db.Integer, primary_key=True)
    report_type = db.Column(db.String(50), nullable=False)
    project_id = db.Column(db.Integer, db.ForeignKey('Projects.id'), nullable=True)
    period_from = db.Column(db.Date, nullable=True)
    period_to = db.Column(db.Date, nullable=True)
    file_format = db.Column(db.String(10), nullable=False)
    file_path = db.Column(db.String(500), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.now)

    project = db.relationship('Project', backref='report_logs', lazy=True)