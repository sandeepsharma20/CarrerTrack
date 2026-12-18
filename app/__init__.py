
from flask import Flask, jsonify

from app.config import Config
from app.extensions import db, jwt


def create_app():

    app = Flask(__name__)

    # Configuration
    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)

    # Import models
    from app.models.user import User
    from app.models.job import Job

    # Import blueprints
    from app.routes.auth_routes import auth_bp
    from app.routes.job_routes import job_bp
    from app.routes.dashboard_routes import dashboard_bp
    from app.routes.ui_routes import ui_bp

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(job_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(ui_bp)

    # Create database tables
    with app.app_context():
        db.create_all()

    # Global error handlers
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            "success": False,
            "message": "Resource not found"
        }), 404

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()

        return jsonify({
            "success": False,
            "message": "Internal server error"
        }), 500

    return app
