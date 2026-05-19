import os
import sys

from flask import Flask, send_from_directory
from flask_cors import CORS
from flask_jwt_extended import JWTManager

from config import config_map
from db import db, migrate


def create_app(config_name=None):
    if config_name is None:
        config_name = os.environ.get("FLASK_ENV", "development")

    app = Flask(__name__, static_folder=None)
    app.config.from_object(config_map.get(config_name, config_map["default"]))

    # Extensions
    db.init_app(app)
    migrate.init_app(app, db)
    JWTManager(app)
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # Import models so they are registered with SQLAlchemy
    from models import User, Turf, Slot, Booking, Wallet, Transaction, Review  # noqa: F401

    # Register Blueprints
    from routes.auth import auth_bp
    from routes.bookings import bookings_bp
    from routes.slots import slots_bp
    from routes.turfs import turfs_bp
    from routes.users import users_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(bookings_bp)
    app.register_blueprint(slots_bp)
    app.register_blueprint(turfs_bp)
    app.register_blueprint(users_bp)

    # ---------- Serve frontend HTML pages ----------
    FRONTEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

    @app.route("/")
    def index():
        return send_from_directory(FRONTEND_DIR, "landingpage.html")

    @app.route("/<path:filename>")
    def serve_frontend(filename):
        return send_from_directory(FRONTEND_DIR, filename)

    # Create tables on first run
    with app.app_context():
        db.create_all()

    return app


if __name__ == "__main__":
    app = create_app()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
