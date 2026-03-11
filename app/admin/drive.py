from app.admin import admin_bp
from app.decorators import role_required
from app.models import *
from app import db
from flask import render_template, redirect, url_for, abort

@admin_bp.route('/drive')
@role_required('admin')
def drives():
    drives = PlacementDrive.query.all()
    return render_template('admin/drives.html', drives = drives)

@admin_bp.route('company/drive/<int:id>/<string:status>', methods = ['POST'])
@role_required('admin')
def drive_status(id, status):
    drive = PlacementDrive.query.get_or_404(id)
    if status in ['pending', 'approved', 'rejected', 'closed'] and status != drive.status:
        drive.status = status
    else :
        abort(403)
    db.session.commit()
    return redirect(url_for('admin.drives'))