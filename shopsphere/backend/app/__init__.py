import os

from flask import Flask

from app.config import config_by_name
from app.extensions import db, migrate, jwt, cors, mail, bcrypt, cache, limiter, ma
from app.middleware.error_handler import register_error_handlers
from app.middleware.request_logger import register_request_logging
from app.middleware.jwt_callbacks import register_jwt_callbacks
from app.middleware.security_headers import register_security_headers
from app.logging.config import setup_logging
from app.api.blueprints import register_blueprints
from app.commands import register_commands
from app.seed import register_seed_commands


def create_app(env=None):
    env = env or os.environ.get("FLASK_ENV", "development")
    app = Flask(__name__)
    app.config.from_object(config_by_name[env])

    # --- Extensions ---
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})
    mail.init_app(app)
    bcrypt.init_app(app)
    cache.init_app(app)
    limiter.init_app(app)
    ma.init_app(app)

    # Import models so Alembic / db.create_all() can discover every table.
    from app import models  # noqa: F401

    # --- Cross-cutting concerns ---
    setup_logging(app)
    register_error_handlers(app)
    register_request_logging(app)
    register_jwt_callbacks(app)
    register_security_headers(app)

    # --- Routes ---
    register_blueprints(app)

    # --- CLI ---
    register_commands(app)
    register_seed_commands(app)

    return app
