from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
from mongoengine import NotUniqueError

from app.models import Opinion, SavedArticle, User
from app.users.forms import LoginForm, RegistrationForm, UpdateProfileForm

users_bp = Blueprint("users", __name__)


def _safe_next(target):
    """Only allow relative redirects back into this site."""
    if target and target.startswith("/") and not target.startswith("//"):
        return target
    return url_for("policy.index")


@users_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("policy.index"))
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data.lower())
        user.set_password(form.password.data)
        try:
            user.save()
        except NotUniqueError:
            flash("That username or email is already registered.", "error")
        else:
            flash("Account created. You can log in now.", "success")
            return redirect(url_for("users.login"))
    return render_template("users/register.html", form=form)


@users_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("policy.index"))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.objects(email=form.email.data.lower()).first()
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            return redirect(_safe_next(request.args.get("next")))
        flash("Incorrect email or password.", "error")
    return render_template("users/login.html", form=form)


@users_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You're logged out.", "info")
    return redirect(url_for("policy.index"))


@users_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    form = UpdateProfileForm(current_user.username, current_user.email)
    if form.validate_on_submit():
        current_user.username = form.username.data
        current_user.email = form.email.data.lower()
        current_user.bio = form.bio.data
        current_user.home_state = form.home_state.data or None
        current_user.save()
        flash("Profile updated.", "success")
        return redirect(url_for("users.profile"))
    if request.method == "GET":
        form.username.data = current_user.username
        form.email.data = current_user.email
        form.bio.data = current_user.bio
        form.home_state.data = current_user.home_state or ""
    me = current_user._get_current_object()
    return render_template(
        "users/profile.html",
        form=form,
        opinions=Opinion.objects(author=me),
        saved_count=SavedArticle.objects(user=me).count(),
    )
