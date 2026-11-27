import os
from dotenv import load_dotenv  # type: ignore

load_dotenv()
os.environ.setdefault("DISABLE_SQLALCHEMY_CEXT", "1")

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:

    SECRET_KEY = os.environ.get("SECRET_KEY", "temporary-secret-key")

    # Use Render/Railway cloud DB if provided, otherwise fall back to SQLite
    DATABASE_URL = os.environ.get("DATABASE_URL") or os.environ.get("MYSQL_PUBLIC_URL")

    if DATABASE_URL:
        if DATABASE_URL.startswith("mysql://"):
            DATABASE_URL = DATABASE_URL.replace("mysql://", "mysql+pymysql://", 1)
        elif DATABASE_URL.startswith("postgres://"):
            DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)
        SQLALCHEMY_DATABASE_URI = DATABASE_URL
    else:
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(BASE_DIR, 'timesense.db')}"

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    EXPORT_FOLDER = os.path.join(BASE_DIR, "exports")