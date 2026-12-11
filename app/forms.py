from flask_wtf import FlaskForm
from wtforms import SubmitField


class DeleteForm(FlaskForm):
    """Empty form: only carries the CSRF token for delete buttons."""
    submit = SubmitField("Delete")
