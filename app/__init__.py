from flask import Flask, redirect, url_for

from app.admin.routes import admin_bp
from app.auth.routes import auth_bp
from app.cli import register_commands
from app.config import Config
from app.extensions import db, login_manager, migrate
from app.models.user import User
from app.transfers.routes import transfers_bp


def create_app(config_object=Config):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_object)

    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)

    app.register_blueprint(auth_bp)
    app.register_blueprint(transfers_bp)
    app.register_blueprint(admin_bp)

    register_commands(app)

    @app.route("/")
    def index():
        return redirect(url_for("transfers.dashboard"))

    return app


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))
