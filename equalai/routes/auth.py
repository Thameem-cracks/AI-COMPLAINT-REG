import re
from functools import wraps
from flask import Blueprint, abort, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from database import get_db
from models.user import find_by_email

bp = Blueprint("auth", __name__)
EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("auth.login", next=request.path))
        return view(*args, **kwargs)
    return wrapped


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            return redirect(url_for("auth.admin_login"))
        if g.user["role"] != "admin":
            abort(403)
        return view(*args, **kwargs)
    return wrapped


def safe_next(default):
    destination = request.args.get("next", "")
    return destination if destination.startswith("/") and not destination.startswith("//") else url_for(default)


@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        errors = []
        if len(name) < 2 or len(name) > 100:
            errors.append("Name must be 2–100 characters.")
        if not EMAIL_RE.fullmatch(email) or len(email) > 254:
            errors.append("Enter a valid email address.")
        if len(password) < 8:
            errors.append("Password must be at least 8 characters.")
        if password != confirm:
            errors.append("Passwords do not match.")
        if find_by_email(email):
            errors.append("An account with this email already exists.")
        if not errors:
            db = get_db()
            db.execute("INSERT INTO users (full_name, email, password_hash) VALUES (?, ?, ?)",
                       (name, email, generate_password_hash(password)))
            db.commit()
            flash("Account created. You can now log in.", "success")
            return redirect(url_for("auth.login"))
        for error in errors:
            flash(error, "danger")
    return render_template("register.html")


def attempt_login(role, template):
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = find_by_email(email)
        if user and user["role"] == role and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            flash("Welcome back!", "success")
            default = "admin.dashboard" if role == "admin" else "user.dashboard"
            return redirect(safe_next(default))
        flash("Invalid email or password.", "danger")
    return render_template(template)


@bp.route("/login", methods=["GET", "POST"])
def login():
    return attempt_login("user", "login.html")


@bp.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    return attempt_login("admin", "admin_login.html")


@bp.post("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("user.home"))
