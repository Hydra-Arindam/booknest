import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy.engine import URL

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent


def build_database_url():
    """Build a MySQL URL without exposing credentials in source code."""
    return URL.create(
        drivername="mysql+pymysql",
        username=os.getenv("DB_USER", "booknest_app"),
        password=os.getenv("DB_PASSWORD", ""),
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        database=os.getenv("DB_NAME", "booknest_db"),
        query={"charset": os.getenv("DB_CHARSET", "utf8mb4")},
    )


def resolve_database_uri():
    """Resolve database URI from DATABASE_URL, SQLite dev fallback, or MySQL."""
    explicit_url = os.getenv("DATABASE_URL")
    if explicit_url:
        return explicit_url
    if os.getenv("DB_ENGINE", "mysql").lower() == "sqlite":
        instance_dir = BASE_DIR / "instance"
        instance_dir.mkdir(exist_ok=True)
        return f"sqlite:///{(instance_dir / 'booknest.db').as_posix()}"
    return build_database_url()


def resolve_engine_options():
    """Return engine options appropriate for the active database backend."""
    uri = resolve_database_uri()
    if str(uri).startswith("sqlite"):
        return {"pool_pre_ping": True}
    return {
        "pool_pre_ping": True,
        "pool_recycle": 280,
        "pool_size": int(os.getenv("DB_POOL_SIZE", "5")),
        "max_overflow": int(os.getenv("DB_MAX_OVERFLOW", "10")),
        "connect_args": {"connect_timeout": int(os.getenv("DB_CONNECT_TIMEOUT", "10"))},
    }


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY")

    SQLALCHEMY_DATABASE_URI = resolve_database_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = resolve_engine_options()

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.getenv("SESSION_COOKIE_SECURE", "0") == "1"
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_SAMESITE = "Lax"
    WTF_CSRF_TIME_LIMIT = 3600

    MAX_CONTENT_LENGTH = int(os.getenv("MAX_CONTENT_LENGTH", str(32 * 1024 * 1024)))
