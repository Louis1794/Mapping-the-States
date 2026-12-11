from flask_wtf import FlaskForm
from wtforms import HiddenField, StringField, SubmitField, TextAreaField
from wtforms.validators import URL, DataRequired, Length, Optional


def _clip(n):
    return lambda v: v[:n] if v else v


class SaveArticleForm(FlaskForm):
    title = HiddenField(validators=[DataRequired()], filters=[_clip(300)])
    url = HiddenField(validators=[DataRequired(), URL()])
    source = HiddenField(filters=[_clip(100)])
    state_code = HiddenField()
    topic = HiddenField()
    note = TextAreaField("Note", validators=[Length(max=500)])
    tags = StringField("Tags (comma separated)", validators=[Optional(), Length(max=200)])
    submit = SubmitField("Save article")


class EditArticleForm(FlaskForm):
    note = TextAreaField("Note", validators=[Length(max=500)])
    tags = StringField("Tags (comma separated)", validators=[Optional(), Length(max=200)])
    submit = SubmitField("Save changes")


def parse_tags(raw):
    """'Health, health , Costs' -> ['health', 'costs'] (max 10, 30 chars each)."""
    seen = []
    for t in (raw or "").split(","):
        t = t.strip().lower()[:30]
        if t and t not in seen:
            seen.append(t)
    return seen[:10]
