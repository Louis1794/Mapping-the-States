from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.articles.forms import EditArticleForm, SaveArticleForm, parse_tags
from app.forms import DeleteForm
from app.models import SavedArticle
from app.states import STATE_CODES, TOPICS
from app.utils import flash_form_errors, get_or_404

articles_bp = Blueprint("articles", __name__)


@articles_bp.route("/save", methods=["POST"])
@login_required
def save():
    form = SaveArticleForm()
    code = form.state_code.data if form.state_code.data in STATE_CODES else None
    back = url_for("policy.state", state_code=code) if code else url_for("articles.saved")

    if not form.validate_on_submit():
        flash_form_errors(form)
        return redirect(back)

    me = current_user._get_current_object()
    if SavedArticle.objects(user=me, url=form.url.data).first():
        flash("You already saved that article.", "info")
        return redirect(back)

    SavedArticle(
        user=me,
        title=form.title.data,
        url=form.url.data,
        source=form.source.data,
        state_code=code,
        topic=form.topic.data if form.topic.data in TOPICS else None,
        note=form.note.data.strip(),
        tags=parse_tags(form.tags.data),
    ).save()
    flash("Article saved to your research.", "success")
    return redirect(back)


@articles_bp.route("/saved")
@login_required
def saved():
    me = current_user._get_current_object()
    query = SavedArticle.objects(user=me)
    all_tags = sorted(query.distinct("tags"))
    tag = request.args.get("tag", "").strip().lower()
    if tag:
        query = query.filter(tags=tag)
    return render_template(
        "articles/saved.html", articles=query, all_tags=all_tags, active_tag=tag, delete_form=DeleteForm()
    )


@articles_bp.route("/<article_id>/edit", methods=["GET", "POST"])
@login_required
def edit(article_id):
    article = get_or_404(SavedArticle, article_id)
    if article.user.id != current_user.id:
        abort(403)
    form = EditArticleForm()
    if form.validate_on_submit():
        article.note = form.note.data.strip()
        article.tags = parse_tags(form.tags.data)
        article.save()
        flash("Saved article updated.", "success")
        return redirect(url_for("articles.saved"))
    if request.method == "GET":
        form.note.data = article.note
        form.tags.data = ", ".join(article.tags)
    return render_template("articles/edit.html", form=form, article=article)


@articles_bp.route("/<article_id>/delete", methods=["POST"])
@login_required
def delete(article_id):
    article = get_or_404(SavedArticle, article_id)
    if article.user.id != current_user.id:
        abort(403)
    if DeleteForm().validate_on_submit():
        article.delete()
        flash("Removed from your saved articles.", "info")
        return redirect(url_for("articles.saved"))
    abort(400)
