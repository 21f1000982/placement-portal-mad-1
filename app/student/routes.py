from app.student import student_bp
from flask import redirect, url_for, render_template, request, abort
from flask_login import current_user
from app import db
from app.decorators import role_required
from app.models import *
from app.forms import StudentProfileForm

@student_bp.route('/dashboard')
@role_required('student')
def dashboard():
    student = current_user.student
    if not student.user.is_active:
        abort(403)

    stats = {
        'total': len(student.applications),
        'applied': len([a for a in student.applications if a.status == 'applied']),
        'shortlisted': len([a for a in student.applications if a.status == 'shortlisted']),
        'selected': len([a for a in student.applications if a.status == 'selected']),
    }

    return render_template('student/dashboard.html', student=student, stats=stats)

@student_bp.route('/drives')
@role_required('student')
def drives():
    student = current_user.student
    
    if not student.user.is_active:
        abort(403)

    el_drives = PlacementDrive.query.filter(
        PlacementDrive.status == 'approved',
        student.cgpa >= PlacementDrive.el_cgpa,
        student.year >= PlacementDrive.el_year,
        PlacementDrive.el_branch.ilike(f"%{student.branch}%")
    ).all()

    data = [
        {
            'id' : drive.id,
            'job_title' : drive.job_title,
            'company' : drive.company.name,
            'description' : drive.description,
            'el_year' : drive.el_year,
            'el_cgpa' : drive.el_cgpa,
            'el_branch' : drive.el_branch,
            'deadline' : drive.deadline,
            'applied' : Application.query.filter_by(
                student_id = student.id,
                drive_id = drive.id
            ).first() is not None
        }
        for drive in el_drives
    ]

    return render_template('/student/drives.html', drives = data)

@student_bp.route('/drive/<int:id>/apply', methods = ['POST'])
@role_required('student')
def drive_apply(id):
    
    student = current_user.student
    if not student.user.is_active:
        abort(403)

    if Application.query.filter_by(student_id = student.id, drive_id = id).first() is None :
        application = Application(
            student_id = student.id,
            drive_id = id,
            status = 'applied'
        )
        db.session.add(application)
        db.session.commit()

    else:
        abort(403)

    return redirect(url_for('student.drives'))

@student_bp.route('/profile', methods = ['GET', 'POST'])
@role_required('student')
def profile():
    student = current_user.student
    if not student.user.is_active:
        abort(403)

    form = StudentProfileForm(obj = student)

    if form.validate_on_submit():
        student.name = form.name.data
        student.phone = form.phone.data
        student.cgpa = form.cgpa.data
        student.resume_path = form.resume_path.data
        student.branch = form.branch.data
        student.year = form.year.data

        db.session.add(student)
        db.session.commit()

        return redirect(url_for('student.profile'))

    return render_template('student/profile.html', student=student, form = form)

@student_bp.route('/application_history')
@role_required('student')
def application_history():
    student = current_user.student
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
    return render_template('student/applications.html', data = data)







