"""Create an administrator using interactive input or environment variables."""
import getpass
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import create_app
from database import get_db
from models.user import find_by_email
from routes.auth import EMAIL_RE
from werkzeug.security import generate_password_hash


def main():
    email = (os.environ.get("EQUALAI_ADMIN_EMAIL") or input("Admin email: ")).strip().lower()
    name = (os.environ.get("EQUALAI_ADMIN_NAME") or input("Admin full name: ")).strip()
    password = os.environ.get("EQUALAI_ADMIN_PASSWORD") or getpass.getpass("Admin password (min 12 characters): ")
    if not EMAIL_RE.fullmatch(email) or len(name) < 2 or len(password) < 12:
        raise SystemExit("Enter a valid email, name, and password of at least 12 characters.")
    app = create_app()
    with app.app_context():
        if find_by_email(email):
            raise SystemExit("This email already has an account.")
        db = get_db()
        db.execute("INSERT INTO users (full_name, email, password_hash, role) VALUES (?, ?, ?, 'admin')",
                   (name, email, generate_password_hash(password)))
        db.commit()
    print(f"Administrator created: {email}")


if __name__ == "__main__":
    main()
