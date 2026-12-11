from flask_wtf import FlaskForm
from wtforms import SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, Optional

from app.states import TOPICS

TOPIC_CHOICES = [(t, t.title()) for t in TOPICS]


class OpinionForm(FlaskForm):
    topic = SelectField("Topic", choices=TOPIC_CHOICES)
    body = TextAreaField("Your opinion", validators=[DataRequired(), Length(min=10, max=1000)])
    submit = SubmitField("Post opinion")


class StateFilterForm(FlaskForm):
    """Submitted with GET, so no CSRF token."""

    class Meta:
        csrf = False

    topic = SelectField("Topic", choices=[("", "All topics")] + TOPIC_CHOICES, default="")
    keyword = StringField("Keyword", validators=[Optional(), Length(max=60)])
    sort = SelectField(
        "Sort by",
        choices=[("publishedAt", "Newest"), ("relevancy", "Most relevant")],
        default="publishedAt",
    )
    submit = SubmitField("Apply")
