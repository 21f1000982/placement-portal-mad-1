from app.admin import admin_bp
from app.decorators import role_required
from app.models import *
from sqlalchemy import or_
from app import db
from flask import render_template, redirect, url_for, abort, request

@admin_bp.route('/student')
@role_required('admin')
def students():
    students = Student.query.all()
    return render_template('admin/students.html', students = students)

@admin_bp.route('/student/<int:id>/blacklist', methods = ['POST'])
@role_required('admin')
def blacklist_student(id):
    student = Student.query.get_or_404(id)
    if student.user.is_active :
        student.user.is_active = False
    else :
        student.user.is_active = True
    db.session.commit()

    return redirect(url_for('admin.students'))

@admin_bp.route('/student/search')
@role_required('admin')
def search_student():
    query = request.args.get('query')
    if not query:
        students = []
    else :
        students = Student.query.filter(
            or_(
                Student.name.ilike(f"%{query}%"),
                Student.user.email.ilike(f"%{query}%"),
                Student.phone.ilike(f"%{query}%"),
            )
        ).all()
    return render_template('admin/students.html', students = students)

@admin_bp.route('/student/<int:id>/application_history')
@role_required('admin')
def student_app_history(id):
    student = Student.query.get_or_404(id)
    data = [
        {
            'id' : app.id,
            'student_name' : app.student.name,
            'company' : app.drive.company.name,
            'job_title' : app.drive.job_title,
            'applied_at' : app.applied_on,
            'status' : app.status
        }
        for app in student.applications
    ]
    return render_template('admin/applications.html', data = data)

@admin_bp.route('/student/<int:id>/delete', methods=['POST'])
@role_required('admin')
def delete_student(id):
    student = Student.query.get_or_404(id)
    db.session.delete(student.user)
    db.session.commit()
    return redirect(url_for('admin.students'))

