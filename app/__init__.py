from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_socketio import SocketIO

from app.models import db
from app.config import config

jwt = JWTManager()
socketio = SocketIO(cors_allowed_origins="*")


def create_app(config_name: str = "default") -> Flask:
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Init extensions
    db.init_app(app)
    jwt.init_app(app)
    socketio.init_app(app)

    # Register WebSocket events
    from app.websocket.events import register_events
    register_events(socketio)

    # Register blueprints
    from app.auth.routes import auth_bp
    from app.tasks.routes import tasks_bp
    from app.analytics.routes import analytics_bp

    app.register_blueprint(auth_bp,       url_prefix="/api/auth")
    app.register_blueprint(tasks_bp,      url_prefix="/api/tasks")
    app.register_blueprint(analytics_bp,  url_prefix="/api/analytics")

    # Serve frontend pages
    from flask import render_template

    @app.route("/")
    def index():
        return render_template("auth/login.html")

    @app.route("/register")
    def register_page():
        return render_template("auth/register.html")

    @app.route("/dashboard")
    def dashboard():
        return render_template("dashboard/index.html")

    # Create tables
    with app.app_context():
        db.create_all()

    return app
