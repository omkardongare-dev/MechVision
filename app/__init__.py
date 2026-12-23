import os, sqlite3
from flask import Flask, g
from werkzeug.security import generate_password_hash
from config import Config

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    os.makedirs(app.config["MODEL_DIR"], exist_ok=True)
    os.makedirs(app.config["DATA_DIR"], exist_ok=True)

    from app.db import init_db
    with app.app_context():
        init_db()

    from app.auth import auth_bp
    from app.dashboard import dashboard_bp
    from app.engines import engines_bp
    from app.models import models_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(engines_bp, url_prefix="/engines")
    app.register_blueprint(models_bp, url_prefix="/models")

    @app.context_processor
    def inject_user():
        from flask import session
        return {"current_user": session.get("user")}

    return app
