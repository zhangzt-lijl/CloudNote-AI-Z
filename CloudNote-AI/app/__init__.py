"""CloudNote-AI application factory and entry point."""

import os
from flask import Flask, jsonify, send_from_directory
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from config import config_map
from app.models import db

jwt = JWTManager()
limiter = Limiter(key_func=get_remote_address)


def create_app(config_name=None):
    """Application factory pattern.

    Creates and configures the Flask application instance.

    Args:
        config_name: Configuration environment name.
                     Options: development, testing, production.

    Returns:
        Configured Flask application instance.
    """
    if config_name is None:
        config_name = os.environ.get("FLASK_ENV", "development")

    app = Flask(__name__, static_folder="../frontend", static_url_path="")
    app.config.from_object(config_map[config_name])

    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    limiter.init_app(app)

    # Register blueprints
    from app.auth import auth_bp
    from app.notes import notes_bp
    from app.ai import ai_bp
    from app.stats import stats_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(notes_bp, url_prefix="/api/notes")
    app.register_blueprint(ai_bp, url_prefix="/api/ai")
    app.register_blueprint(stats_bp, url_prefix="/api/stats")

    # Register error handlers
    register_error_handlers(app)

    # Register CLI commands
    register_commands(app)

    # Serve frontend
    @app.route("/")
    def index():
        return send_from_directory(app.static_folder, "index.html")

    @app.route("/<path:path>")
    def serve_static(path):
        return send_from_directory(app.static_folder, path)

    # Create tables
    with app.app_context():
        from app import models  # noqa: F401

        db.create_all()

    return app


def register_error_handlers(app):
    """Register JSON error handlers for common HTTP errors."""

    @app.errorhandler(400)
    def bad_request(e):
        return jsonify({"error": "Bad Request", "message": str(e)}), 400

    @app.errorhandler(401)
    def unauthorized(e):
        return jsonify({"error": "Unauthorized", "message": "Authentication required"}), 401

    @app.errorhandler(403)
    def forbidden(e):
        return jsonify({"error": "Forbidden", "message": "You don't have permission"}), 403

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "Not Found", "message": "Resource not found"}), 404

    @app.errorhandler(429)
    def rate_limit_exceeded(e):
        return jsonify({"error": "Rate Limit Exceeded", "message": "Too many requests"}), 429

    @app.errorhandler(500)
    def internal_error(e):
        return jsonify({"error": "Internal Server Error", "message": "Something went wrong"}), 500


def register_commands(app):
    """Register custom CLI commands."""

    @app.cli.command("init-db")
    def init_db():
        """Initialize the database with default data."""
        from app.models import User, Note, Tag

        db.create_all()
        print("Database initialized successfully.")

    @app.cli.command("create-user")
    def create_user():
        """Create a test user interactively."""
        import getpass
        from werkzeug.security import generate_password_hash

        username = input("Username: ")
        email = input("Email: ")
        password = getpass.getpass("Password: ")

        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
        )
        db.session.add(user)
        db.session.commit()
        print(f"User '{username}' created successfully.")
