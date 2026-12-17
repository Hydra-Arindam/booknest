from flask import Flask, jsonify, render_template, request
from werkzeug.middleware.proxy_fix import ProxyFix

from .config import Config
from .extensions import csrf, db, limiter, login_manager, migrate


def create_app(config_class=Config):
    app = Flask(__name__)
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
    app.config.from_object(config_class)
    if not app.config.get("SECRET_KEY"):
        raise RuntimeError(
            "SECRET_KEY is required. Copy .env.example to .env and configure it."
        )

    db.init_app(app)
    login_manager.init_app(app)

    # Register model metadata before Flask-Migrate inspects db.metadata.
    from . import models  # noqa: F401

    migrate.init_app(app, db)
    csrf.init_app(app)
    limiter.init_app(app)

    from .routes.auth import auth_bp
    from .routes.catalog import catalog_bp
    from .routes.library import library_bp
    from .routes.main import main_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(catalog_bp)
    app.register_blueprint(library_bp)

    if not app.config.get("TESTING") and str(
        app.config.get("SQLALCHEMY_DATABASE_URI", "")
    ).startswith("sqlite"):
        with app.app_context():
            db.create_all()
            from .seed import seed_database

            seed_database()

    @app.cli.command("init-db")
    def init_db_command():
        """Create database tables and load initial catalog data."""
        db.create_all()
        from .seed import seed_database

        seed_database()
        print("BOOKNEST database initialized and seeded.")

    @app.cli.command("seed")
    def seed_command():
        """Seed initial catalog data into an existing database."""
        from .seed import seed_database

        seed_database()
        print("BOOKNEST seed complete.")

    @app.errorhandler(403)
    def forbidden(_error):
        if request.accept_mimetypes.best == "application/json":
            return jsonify(error="Forbidden"), 403
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(_error):
        if request.accept_mimetypes.best == "application/json":
            return jsonify(error="Not found"), 404
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_error(_error):
        db.session.rollback()
        if request.accept_mimetypes.best == "application/json":
            return jsonify(error="Internal server error"), 500
        return render_template("errors/500.html"), 500

    return app
