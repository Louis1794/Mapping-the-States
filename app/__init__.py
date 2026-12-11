from flask import Flask, render_template
from flask_login import LoginManager
from flask_wtf import CSRFProtect
from mongoengine import connect

from config import Config

login_manager = LoginManager()
login_manager.login_view = "users.login"
login_manager.login_message_category = "info"
csrf = CSRFProtect()


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # connect() is lazy, so the app starts even if MongoDB isn't running yet.
    connect(host=app.config["MONGODB_URI"], serverSelectionTimeoutMS=3000)
    login_manager.init_app(app)
    csrf.init_app(app)

    from app.users.routes import users_bp
    from app.policy.routes import policy_bp
    from app.articles.routes import articles_bp

    app.register_blueprint(users_bp, url_prefix="/users")
    app.register_blueprint(policy_bp)
    app.register_blueprint(articles_bp, url_prefix="/articles")

    @app.errorhandler(403)
    def forbidden(e):
        return render_template("403.html"), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template("404.html"), 404

    return app
