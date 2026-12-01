import os
import secrets
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
INSTANCE_DIR = BASE_DIR / "instance"


def local_secret():
    INSTANCE_DIR.mkdir(exist_ok=True)
    secret_file = INSTANCE_DIR / ".secret_key"
    if not secret_file.exists():
        secret_file.write_text(secrets.token_urlsafe(48), encoding="utf-8")
    return secret_file.read_text(encoding="utf-8").strip()


class Config:
    SECRET_KEY = os.environ.get("EQUALAI_SECRET_KEY") or local_secret()
    DATABASE = os.environ.get("EQUALAI_DATABASE") or str(INSTANCE_DIR / "equalai.sqlite")
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.environ.get("EQUALAI_HTTPS") == "1"
    WTF_CSRF_TIME_LIMIT = None
