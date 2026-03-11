from app.auth import auth
from app.forms import LoginForm, StudentRegistrationForm, CompanyRegistrationForm
from flask_login import current_user, login_user, logout_user
from flask import render_template, redirect, url_for, abort
from app.models import User, Company, Student
from app import db

@auth.route('/login', methods = ['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin.dashboard'))
        
        elif current_user.role == 'company':
            return redirect(url_for('company.dashboard'))
        
        else:
            return redirect(url_for('student.dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        
        login_user(form.user)
        
        if form.user.role == 'admin':
            return redirect(url_for('admin.dashboard'))
        
        elif form.user.role == 'company':
            return redirect(url_for('company.dashboard'))
        
        else:
            return redirect(url_for('student.dashboard'))


    return render_template('auth/login.html', form = form)

@auth.route('/register/<string:role>', methods = ['GET', 'POST'])
def register(role):
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin.dashboard'))
        
        elif current_user.role == 'company':
            return redirect(url_for('company.dashboard'))
        
        else:
            return redirect(url_for('student.dashboard'))

    if role == 'company':
        
        form = CompanyRegistrationForm()
        
        if form.validate_on_submit():
            user = User(email = form.email.data, role = 'company')
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.flush()

            company = Company(
                user_id = user.id,
                name = form.name.data,
                hr_name = form.hr_name.data,
                hr_contact = form.hr_contact.data,
                description = form.description.data,
                website = form.website.data,
            )

            db.session.add(company)
            db.session.commit()
            return redirect(url_for('auth.login'))
        return render_template('auth/CompanyRegistration.html', form = form)
    
    elif role == 'student':
        form = StudentRegistrationForm()
        
        if form.validate_on_submit():
            user = User(email = form.email.data, role = 'student')
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.flush()
            
            student = Student(
                user_id = user.id,
                name = form.name.data,
                phone = form.phone.data,
                cgpa = form.cgpa.data,
                branch = form.branch.data,
                year = form.year.data,
                resume_path = form.resume_path.data
            )

            db.session.add(student)
            db.session.commit()
            return redirect(url_for('auth.login'))
        return render_template('auth/Student.html', form = form)
    else :
        abort(404)

@auth.route('/logout')
def logout():
    logout_user()
    return redirect(url_for ('main.index'))
        