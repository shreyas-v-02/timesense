import os
from dotenv import load_dotenv

load_dotenv()
os.environ.setdefault('DISABLE_SQLALCHEMY_CEXT', '1')

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'timesense-super-secret-key-2024')

    # ── MySQL connection ──────────────────────────────────────────────────────
    MYSQL_HOST     = os.environ.get('MYSQL_HOST',     'localhost')
    MYSQL_USER     = os.environ.get('MYSQL_USER',     'root')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', 'root')   # ← change this
    MYSQL_DB       = os.environ.get('MYSQL_DB',       'timesense')
    MYSQL_PORT     = int(os.environ.get('MYSQL_PORT', 3306))

    SQLALCHEMY_DATABASE_URI = (
        f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}"
        f"@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ── Upload / export paths ─────────────────────────────────────────────────
    EXPORT_FOLDER = os.path.join(os.path.dirname(__file__), 'exports')
