"""
app.py  ─  TimeSense Flask Application Entry Point
"""
import os
from flask import Flask, redirect, render_template, url_for
from flask_login import LoginManager
from config import Config
from models import db, User
from routes.auth import auth_bp
from routes.timesheet import ts_bp
from routes.manager import mgr_bp
from routes.reports import rpt_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # ── Extensions ───────────────────────────────────────────────────────
    db.init_app(app)

    login_manager = LoginManager(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'warning'

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    # ── Blueprints ───────────────────────────────────────────────────────
    app.register_blueprint(auth_bp)
    app.register_blueprint(ts_bp)
    app.register_blueprint(mgr_bp)
    app.register_blueprint(rpt_bp)

    # ── Root redirect ────────────────────────────────────────────────────
    @app.route('/')
    def index():
        return redirect(url_for('auth.login'))

    # ── 403 handler ──────────────────────────────────────────────────────
    @app.errorhandler(403)
    def forbidden(e):
        return render_template('403.html'), 403

    # ── 404 handler ──────────────────────────────────────────────────────
    @app.errorhandler(404)
    def not_found(e):
        return render_template('403.html'), 404

    # ── Create tables (if they don't exist) ──────────────────────────────
    with app.app_context():
        db.create_all()

    # ── Ensure export folder exists ──────────────────────────────────────
    os.makedirs(app.config.get('EXPORT_FOLDER', 'exports'), exist_ok=True)

    return app


if __name__ == '__main__':
    application = create_app()
    application.run(debug=True, host='0.0.0.0', port=5000)
