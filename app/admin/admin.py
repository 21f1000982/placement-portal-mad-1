from app.admin import admin_bp
from app.decorators import role_required
from app.models import *
from app import db
from flask import render_template, redirect, url_for, abort, jsonify

@admin_bp.route('/dashboard')
@role_required('admin')
def dashboard():
    data = {
        'student_num': Student.query.count(),
        'company_num': Company.query.filter_by(approval_status='approved').count(),
        'drives_num': PlacementDrive.query.filter_by(status='approved').count(),
        'application_num': Application.query.count(),
        'application_rejected': Application.query.filter_by(status='rejected').count(),
        'application_shortlisted': Application.query.filter_by(status='shortlisted').count(),
        'application_applied': Application.query.filter_by(status='applied').count(),
        'application_selected': Application.query.filter_by(status='selected').count(),
    }
    companies = Company.query.filter_by(approval_status='approved').all()
    data['company_labels'] = [c.name for c in companies]
    data['company_app_counts'] = [
        sum(len(d.applications) for d in c.drives)
        for c in companies
    ]
    return render_template('admin/dashboard.html', data=data)

@admin_bp.route('/application')
@role_required('admin')
def view_application():
    applications = Application.query.all()
    data = []
    for app in applications :
        data.append(
            {
                'id' : app.id,
                'student_name' : app.student.name,
                'company_name' : app.drive.company.name,
                'job_title' : app.drive.job_title,
                'applied_at' : app.applied_on,
                'status' : app.status
            }
        )

    return render_template('admin/applications.html', data = data)