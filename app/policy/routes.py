from datetime import datetime

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from pymongo.errors import PyMongoError

from app.forms import DeleteForm
from app.models import Opinion
from app.policy.forms import OpinionForm, StateFilterForm
from app.services.news_client import NewsClient
from app.states import STATES
from app.utils import flash_form_errors, get_or_404

policy_bp = Blueprint("policy", __name__)
news_client = NewsClient()


@policy_bp.route("/")
def index():
    return render_template("index.html", states=STATES)


@policy_bp.route("/state/<state_code>")
def state(state_code):
    code = state_code.upper()
    if code not in STATES:
        abort(404)

    filter_form = StateFilterForm(formdata=request.args)
    if not filter_form.validate():
        filter_form = StateFilterForm()
    topic = filter_form.topic.data or ""
    keyword = (filter_form.keyword.data or "").strip()
    sort = filter_form.sort.data or "publishedAt"

    articles, news_error = news_client.search(code, STATES[code], topic, keyword, sort)

    db_error = False
    opinions = []
    try:
        query = Opinion.objects(state_code=code)
        if topic:
            query = query.filter(topic=topic)
        opinions = list(query)
    except PyMongoError:
        db_error = True

    return render_template(
        "state.html",
        code=code,
        name=STATES[code],
        articles=articles,
        news_error=news_error,
        opinions=opinions,
        db_error=db_error,
        filter_form=filter_form,
        opinion_form=OpinionForm(),
        delete_form=DeleteForm(),
        topic=topic,
    )


@policy_bp.route("/state/<state_code>/opinions", methods=["POST"])
@login_required
def add_opinion(state_code):
    code = state_code.upper()
    if code not in STATES:
        abort(404)
    form = OpinionForm()
    if form.validate_on_submit():
        Opinion(
            author=current_user._get_current_object(),
            state_code=code,
            topic=form.topic.data,
            body=form.body.data.strip(),
        ).save()
        flash("Opinion posted.", "success")
    else:
        flash_form_errors(form)
    return redirect(url_for("policy.state", state_code=code) + "#opinions")


@policy_bp.route("/opinions/<opinion_id>/edit", methods=["GET", "POST"])
@login_required
def edit_opinion(opinion_id):
    opinion = get_or_404(Opinion, opinion_id)
    if opinion.author.id != current_user.id:
        abort(403)
    form = OpinionForm()
    if form.validate_on_submit():
        opinion.topic = form.topic.data
        opinion.body = form.body.data.strip()
        opinion.updated_at = datetime.utcnow()
        opinion.save()
        flash("Opinion updated.", "success")
        return redirect(url_for("policy.state", state_code=opinion.state_code) + "#opinions")
    if request.method == "GET":
        form.topic.data = opinion.topic
        form.body.data = opinion.body
    return render_template("policy/edit_opinion.html", form=form, opinion=opinion, name=STATES[opinion.state_code])


@policy_bp.route("/opinions/<opinion_id>/delete", methods=["POST"])
@login_required
def delete_opinion(opinion_id):
    opinion = get_or_404(Opinion, opinion_id)
    if opinion.author.id != current_user.id:
        abort(403)
    if DeleteForm().validate_on_submit():
        code = opinion.state_code
        opinion.delete()
        flash("Opinion deleted.", "info")
        return redirect(url_for("policy.state", state_code=code) + "#opinions")
    abort(400)
