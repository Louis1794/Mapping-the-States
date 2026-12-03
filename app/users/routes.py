from flask import Blueprint, redirect, url_for
from flask_login import login_required, logout_user

users_bp = Blueprint("users", __name__)



@users_bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("users.login"))

