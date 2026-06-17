"""AeroX Flask application factory."""

from __future__ import annotations

import os

from flask import Flask
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect

from aerox.web.auth import auth_bp, init_oauth
from aerox.web.config import Config
from aerox.web.database import User, db
from aerox.web.errors import errors_bp
from aerox.web.routes import main_bp


def create_app(config_class: type = Config) -> Flask:
    app = Flask(
        __name__,
        template_folder=os.path.join(os.path.dirname(__file__), "web", "templates"),
        static_folder=os.path.join(os.path.dirname(__file__), "web", "static"),
    )
    app.config.from_object(config_class)

    # Extensions
    db.init_app(app)
    CSRFProtect(app)
    init_oauth(app)

    login_manager = LoginManager()
    login_manager.login_view = "auth.login"
    login_manager.login_message_category = "info"
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Blueprints
    app.register_blueprint(errors_bp)
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(main_bp)

    # Create tables
    with app.app_context():
        db.create_all()

    return app


def main() -> None:
    app = create_app()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)


if __name__ == "__main__":
    main()
