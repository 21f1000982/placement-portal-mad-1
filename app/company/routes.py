from app.company import company_bp
from app.decorators import role_required
from app.models import *
from flask import render_template, request, url_for, redirect, abort
from flask_login import current_user
from app.forms import DriveForm

@company_bp.route('/dashboard')
@role_required('company')
def dashboard():
    company = current_user.company
    drives = company.drives

    stats = {
        'total_drives': len(drives),
        'total_applicants': sum(len(d.applications) for d in drives),
        'total_shortlisted': sum(len([a for a in d.applications if a.status == 'shortlisted']) for d in drives),
        'total_selected': sum(len([a for a in d.applications if a.status == 'selected']) for d in drives),
    }

    drive_data = [
        {
            'id': drive.id,
            'job_title': drive.job_title,
            'deadline': drive.deadline,
            'status': drive.status,
            'applied': len(drive.applications),
            'shortlisted': len([a for a in drive.applications if a.status == 'shortlisted']),
            'selected': len([a for a in drive.applications if a.status == 'selected']),
            'rejected': len([a for a in drive.applications if a.status == 'rejected']),
        }
        for drive in drives
    ]

    return render_template('company/dashboard.html', company=company, stats=stats, drive_data=drive_data)

@company_bp.route('/drive/<int:drive_id>/applications/<int:application_id>/<string:status>', methods=['POST'])
@role_required('company')
def application_status(drive_id ,application_id, status):
    
    if current_user.company.approval_status != 'approved':
        abort(403)
    
    drive = PlacementDrive.query.get_or_404(drive_id)
    
    if current_user.company.id != drive.company.id:
        abort(403)
    
    application = Application.query.get_or_404(application_id)
    drive = PlacementDrive.query.get_or_404(drive_id)

    if drive.status != 'approved' : 
        abort(403)

    if status in ['shortlisted', 'selected', 'rejected'] and status != application.status:
        application.status = status
        
    else :
        abort(403)

    db.session.commit()
    return redirect(url_for('company.drive_applications',drive_id = drive_id))

@company_bp.route('/drive/create', methods=['GET', 'POST'])
@role_required('company')
def drive_create():
    if current_user.company.approval_status != 'approved':
        abort(403)
    
    form = DriveForm()
    if form.validate_on_submit():
        drive = PlacementDrive(
            company_id = current_user.company.id,
            job_title = form.job_title.data,
            description = form.description.data,
            el_cgpa = form.el_cgpa.data,
            el_year = form.el_year.data,
            el_branch = form.el_branch.data,
            deadline = form.deadline.data,
            status = 'pending'
        )
        db.session.add(drive),
        db.session.commit()
        return redirect(url_for('company.drive_create'))

    return render_template('company/create_drive.html', form = form)

@company_bp.route('/drive/<int:drive_id>/delete', methods=['POST'])
@role_required('company')
def drive_delete(drive_id):
    drive = PlacementDrive.query.get_or_404(drive_id)
    if drive.applications:
        abort(403)
    
    db.session.delete(drive)
    db.session.commit()
    return redirect(url_for('company.drives'))

@company_bp.route('/drive/<int:drive_id>/edit', methods=['GET', 'POST'])
@role_required('company')
def drive_edit(drive_id):
    
    drive = PlacementDrive.query.get_or_404(drive_id)
    
    if drive.company_id != current_user.company.id:
        abort(403)
    form = DriveForm(obj=drive)
    if form.validate_on_submit():
        drive.job_title = form.job_title.data
        drive.description = form.description.data
        drive.el_branch = form.el_branch.data
        drive.el_cgpa = form.el_cgpa.data
        drive.el_year = form.el_year.data
        drive.deadline = form.deadline.data
        drive.status = 'pending'
        db.session.commit()
        return redirect(url_for('company.drives'))
    return render_template('company/edit_drive.html', form=form, drive=drive)

@company_bp.route('/drive/<int:drive_id>/applications')
@role_required('company')
def drive_applications(drive_id):
    if current_user.company.approval_status != 'approved':
        abort(403)
    
    drive = PlacementDrive.query.filter_by(id = drive_id).get_or_404()
    
    if current_user.company.id != drive.company.id :
        abort(403)
    if drive.status in ['approved', 'closed']:
        applications = drive.applications
        data = [
            {
                'id' : app.id,
                'drive_id' : app.drive.id,
                'name' : app.student.name,
                'resume_path' : app.student.resume_path,
                'branch' : app.student.branch,
                'cgpa' : app.student.cgpa,
                'year' : app.student.year,
                'status' : app.status,
                'applied_on' : app.applied_on
            }
            for app in applications
        ]
        return render_template('company/applications.html', data = data)
    else:
        abort(403)

@company_bp.route('/drives')
@role_required('company')
def drives():
    if current_user.company.approval_status != 'approved':
        abort(403)
    company = current_user.company
    drives = company.drives
    return render_template('company/drives.html', drives = drives)

from app.forms import DriveForm, CompanyProfileForm

@company_bp.route('/profile/edit', methods=['GET', 'POST'])
@role_required('company')
def edit_profile():
    company = current_user.company
    form = CompanyProfileForm(obj=company)
    if form.validate_on_submit():
        company.name = form.name.data
        company.description = form.description.data
        company.website = form.website.data
        company.hr_name = form.hr_name.data
        company.hr_contact = form.hr_contact.data
        db.session.commit()
        return redirect(url_for('company.dashboard'))
    return render_template('company/edit_profile.html', form=form)

@company_bp.route('/drive/<int:drive_id>/status/<string:status>', methods=['POST'])
@role_required('company')
def drive_status(drive_id, status):
    drive = PlacementDrive.query.get_or_404(drive_id)
    if status == 'closed' and drive.status in 'approved':
        drive.status = 'closed'
    else:
        abort(403)
    db.session.commit()
    return redirect(url_for('company.drives'))




