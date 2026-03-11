from app.models import User
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, DateField, SubmitField, FloatField, IntegerField
from wtforms.validators import DataRequired, ValidationError, Email, EqualTo, Length, NumberRange

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')

    def validate(self, extra_validators = None):
        if not super().validate(extra_validators):
            return False
        user = User.query.filter_by(email = self.email.data).first()
        if not user or not user.check_password(self.password.data):
            self.email.errors.append('Invalid email or password')
            return False
        self.user = user
        return True

class StudentRegistrationForm(FlaskForm):
    email = StringField('Email', validators = [DataRequired(), Email()])
    password = PasswordField('Password', validators = [DataRequired()])
    password_2 = PasswordField('Repeat Password', validators = [DataRequired(), EqualTo('password')])
    name = StringField('Name', validators = [DataRequired()])
    phone = StringField('Phone', validators = [DataRequired(), Length(min = 10, max = 10)])
    cgpa = FloatField('CGPA', validators = [DataRequired(), NumberRange(min = 0, max = 10)])
    branch = StringField('Branch', validators = [DataRequired()])
    year = IntegerField('Year', validators = [DataRequired(), NumberRange(min = 1, max = 4)])
    resume_path = StringField('Resume path')
    submit = SubmitField('Submit')

    def validate_email(self, email):
        user = User.query.filter_by(email = email.data).first()
        if user is not None:
            raise ValidationError('Email already exists')

class CompanyRegistrationForm(FlaskForm):
    email = StringField('Email', validators = [DataRequired(), Email()])
    password = PasswordField('Password', validators = [DataRequired()])
    password_2 = PasswordField('Repeat Password', validators = [DataRequired(), EqualTo('password')])
    name = StringField('Name', validators = [DataRequired()])
    hr_name = StringField('Name', validators = [DataRequired()])
    hr_contact = StringField('HR Contact', validators = [DataRequired()])
    description = StringField('Industry', validators = [DataRequired()])
    website = StringField('Website', validators = [DataRequired()])
    submit = SubmitField('Submit')

    def validate_email(self, email):
        user = User.query.filter_by(email = email.data).first()
        if user is not None:
            raise ValidationError('Email already exists')

class DriveForm(FlaskForm):
    job_title = StringField('Job Title', validators = [DataRequired()])
    description = StringField('Description', validators = [DataRequired()])
    el_branch = StringField('Eligible Branches', validators = [DataRequired()])
    el_cgpa = FloatField('Minimum CGPA', validators = [DataRequired(), NumberRange(min = 0, max = 10)])
    el_year = IntegerField('Eligible Year', validators = [DataRequired(), NumberRange(min=1, max = 4)])
    deadline = DateField('Deadline', validators = [DataRequired()])
    submit = SubmitField('Submit')

class StudentProfileForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired()])
    phone = StringField('Phone', validators=[Length(min=0, max=10)])
    cgpa = FloatField('CGPA', validators=[DataRequired(), NumberRange(min=0, max=10)])
    branch = StringField('Branch', validators=[DataRequired()])
    year = IntegerField('Year', validators=[DataRequired(), NumberRange(min=1, max=4)])
    resume_path = StringField('Resume path')
    submit = SubmitField('Submit')

class CompanyProfileForm(FlaskForm):
    name = StringField('Company Name', validators=[DataRequired()])
    description = StringField('Description', validators=[DataRequired()])
    website = StringField('Website', validators=[DataRequired()])
    hr_name = StringField('HR Name', validators=[DataRequired()])
    hr_contact = StringField('HR Contact', validators=[DataRequired()])
    submit = SubmitField('Submit')