from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()


class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id            = db.Column(db.Integer,     primary_key=True)
    name          = db.Column(db.String(100), nullable=False)
    email         = db.Column(db.String(150), nullable=False, unique=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role          = db.Column(db.Enum('employee', 'manager'), default='employee')
    department    = db.Column(db.String(100), default='General')
    created_at    = db.Column(db.DateTime,    default=datetime.utcnow)

    entries = db.relationship('TimesheetEntry', backref='user', lazy='dynamic')

    def is_manager(self):
        return self.role == 'manager'


class Project(db.Model):
    __tablename__ = 'projects'

    id          = db.Column(db.Integer,     primary_key=True)
    name        = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    client      = db.Column(db.String(100))
    status      = db.Column(db.Enum('active', 'completed', 'on_hold'), default='active')
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

    entries = db.relationship('TimesheetEntry', backref='project', lazy='dynamic')


class Category(db.Model):
    __tablename__ = 'categories'

    id    = db.Column(db.Integer,    primary_key=True)
    name  = db.Column(db.String(60), nullable=False, unique=True)
    color = db.Column(db.String(7),  default='#4e73df')

    entries = db.relationship('TimesheetEntry', backref='category', lazy='dynamic')


class TimesheetEntry(db.Model):
    __tablename__ = 'timesheet_entries'

    id                    = db.Column(db.Integer,      primary_key=True)
    user_id               = db.Column(db.Integer,      db.ForeignKey('users.id'),      nullable=False)
    project_id            = db.Column(db.Integer,      db.ForeignKey('projects.id'),   nullable=False)
    category_id           = db.Column(db.Integer,      db.ForeignKey('categories.id'), nullable=True)
    date                  = db.Column(db.Date,         nullable=False)
    hours                 = db.Column(db.Numeric(4,2), nullable=False)
    description           = db.Column(db.Text,         nullable=False)
    ai_suggested_category = db.Column(db.String(60))
    ai_confidence         = db.Column(db.Numeric(5,4), default=0)
    is_confirmed          = db.Column(db.Boolean,      default=False)
    created_at            = db.Column(db.DateTime,     default=datetime.utcnow)
