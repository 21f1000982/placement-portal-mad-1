from app import db, login
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)

    email = db.Column(db.String(120), unique=True, index=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    # admin / student / company
    role = db.Column(db.String(20), nullable=False)

    # blacklisted or not
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    student = db.relationship('Student', backref='user', uselist=False, cascade = 'all, delete-orphan')
    company = db.relationship('Company', backref='user', uselist=False, cascade = 'all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<User {self.email} ({self.role})>"


@login.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

    name = db.Column(db.String(100), nullable = False)
    phone = db.Column(db.String(15))
    cgpa = db.Column(db.Float, nullable = False)
    branch = db.Column(db.String(30), nullable = False)
    year = db.Column(db.Integer, nullable = False)
    
    resume_path = db.Column(db.String(255))

    # Relationship
    applications = db.relationship('Application', backref='student', lazy=True, cascade = 'all, delete-orphan')

    def __repr__(self):
        return f"<Student {self.name}>"

class Company(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

    name = db.Column(db.String(150))
    hr_contact = db.Column(db.String(100))
    hr_name = db.Column(db.String(100))
    website = db.Column(db.String(100))
    description = db.Column(db.String(300))

    # pending / approved / rejected
    approval_status = db.Column(db.String(20), default="pending")

    # Relationship
    drives = db.relationship('PlacementDrive', backref='company', lazy=True, cascade = 'all, delete-orphan')

    def __repr__(self):
        return f"<Company {self.name} ({self.approval_status})>"


class PlacementDrive(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    company_id = db.Column(db.Integer, db.ForeignKey('company.id'), nullable=False)

    job_title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.String(300), nullable=False)
    el_branch = db.Column(db.String(300), nullable=False)
    el_year = db.Column(db.Integer, nullable = False)
    el_cgpa = db.Column(db.Float, nullable = False)

    deadline = db.Column(db.DateTime, nullable=False)

    # pending / approved / rejected / closed
    status = db.Column(db.String(20), default="pending")

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship
    applications = db.relationship('Application', backref='drive', lazy=True, cascade = 'all, delete-orphan')

    def __repr__(self):
        return f"<Drive {self.job_title} ({self.status})>"


class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    drive_id = db.Column(db.Integer, db.ForeignKey('placement_drive.id'), nullable=False)

    applied_on = db.Column(db.DateTime, default=datetime.utcnow)

    # applied / shortlisted / selected / rejected
    status = db.Column(db.String(20), default="applied")

    # Prevent duplicate applications
    __table_args__ = (
        db.UniqueConstraint('student_id', 'drive_id', name='unique_application'),
    )

    def __repr__(self):
        return f"<Application Student:{self.student_id} Drive:{self.drive_id}>"