from flask import Blueprint
from flask import Flask
from . import routes

app = Flask(__name__)
app.register_blueprint(auth_bp, url_prefix='/auth')


def create_app():
    app = Flask(__name__)

    # Import and register blueprints
    from .auth import auth_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')

    return app



