from app.admin import admin_bp
from app.decorators import role_required
from app.models import *
from app import db
from sqlalchemy import or_
from flask import render_template, redirect, url_for, abort, request
from flask_login import current_user

@admin_bp.route('/companies')
@role_required('admin')
def companies():
    companies = Company.query.all()
    return render_template('admin/companies.html', companies = companies)

@admin_bp.route('/companies/search')
@role_required('admin')
def search_company():
    query = request.args.get('query')
    if not query:
        companies = []
    else :
        companies = Company.query.filter(
            or_(
                Company.name.ilike(f"%{query}%"),
                Company.hr_contact.ilike(f"%{query}%"),
                Company.approval_status.ilike(f"%{query}%")
            )
        ).all()
    return render_template('admin/companies.html', companies = companies)


@admin_bp.route('/company/<int:id>/status/<string:status>', methods = ['POST'])
@role_required('admin')
def approve_company(id, status):
    company = Company.query.get_or_404(id)

    if status not in ['approved', 'rejected', 'pending']:
        abort(404)

    if company.approval_status != status:
        company.approval_status = status
        db.session.commit()
    else:
        abort(403)
    return redirect(url_for('admin.companies'))


@admin_bp.route('/company/<int:id>/blacklist', methods=['POST'])
@role_required('admin')
def blacklist_company(id):
    company = Company.query.get_or_404(id)
    if company.user.is_active:
        company.user.is_active = False
        for drive in company.drives:  
            drive.status = 'closed'
    else:
        company.user.is_active = True 
    return redirect(url_for('admin.companies'))

@admin_bp.route('/company/<int:id>/delete', methods=['POST'])
@role_required('admin')
def delete_company(id):
    company = Company.query.get_or_404(id)
    db.session.delete(company.user)
    db.session.commit()
    return redirect(url_for('admin.companies'))