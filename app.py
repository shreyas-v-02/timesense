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

    db.init_app(app)

    # ... your existing blueprints/routes stay here ...

    with app.app_context():
        from models import Project, Category  # Make sure these match your models.py names
        db.create_all()

        # Add default projects if the table is empty
        if Project.query.count() == 0:
            default_projects = [
                Project(name="Website Redesign"),
                Project(name="Mobile App"),
                Project(name="Internal Tools"),
            ]
            db.session.add_all(default_projects)

        # Add default categories if the table is empty
        if Category.query.count() == 0:
            default_categories = [
                Category(name="Development"),
                Category(name="Testing"),
                Category(name="Bug Fixing"),
                Category(name="Documentation"),
            ]
            db.session.add_all(default_categories)

        db.session.commit()

    return app


if __name__ == '__main__':
    application = create_app()
    application.run(debug=True, host='0.0.0.0', port=5000)
