from flask_wtf import FlaskForm
from wtforms import BooleanField, PasswordField, SelectField, StringField, EmailField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError

from app.models import User
from app.states import STATES

STATE_CHOICES = [("", "No home state")] + [(c, n) for c, n in STATES.items()]


class RegistrationForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=30)])
    email = EmailField('Email', validators=[DataRequired(), Email(message="Enter a valid email with an active mail domain.", check_deliverability=True)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=8, message="Use at least 8 characters.")])
    confirm = PasswordField("Confirm password", validators=[DataRequired(), EqualTo("password", message="Passwords must match.")])
    submit = SubmitField("Create account")

    def validate_username(self, field):
        if User.objects(username=field.data).first():
            raise ValidationError("That username is taken.")

    def validate_email(self, field):
        if User.objects(email=field.data.lower()).first():
            raise ValidationError("An account with that email already exists.")
    
    # def validate_real_email():
    #     email_verify = field.data.
    #     if User.objects(email=field.data)
        


class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    remember = BooleanField("Keep me logged in")
    submit = SubmitField("Log in")


class UpdateProfileForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=30)])
    email = StringField("Email", validators=[DataRequired(), Email()])
    bio = TextAreaField("Bio", validators=[Length(max=300)])
    home_state = SelectField("Home state", choices=STATE_CHOICES)
    submit = SubmitField("Save changes")

    def __init__(self, original_username, original_email, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.original_username = original_username
        self.original_email = original_email

    def validate_username(self, field):
        if field.data != self.original_username and User.objects(username=field.data).first():
            raise ValidationError("That username is taken.")

    def validate_email(self, field):
        if field.data.lower() != self.original_email and User.objects(email=field.data.lower()).first():
            raise ValidationError("An account with that email already exists.")
