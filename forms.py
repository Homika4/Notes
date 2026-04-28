from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, EqualTo

class RegisterForm(FlaskForm):
    username = StringField("username", [DataRequired()])
    password = PasswordField("password", [DataRequired()])
    confirm = PasswordField("password", [DataRequired(), EqualTo("password")])
    submit = SubmitField('OK')

class LoginForm(FlaskForm):
    username = StringField("username", [DataRequired()])
    password = PasswordField("password", [DataRequired()])
    submit = SubmitField('OK')

class AddForm(FlaskForm):
    task = StringField("Add a task", [DataRequired()])
    submit = SubmitField('OK')

class EditForm(FlaskForm):
    task = StringField("Edit a task", [DataRequired()])
    submit = SubmitField('OK')
