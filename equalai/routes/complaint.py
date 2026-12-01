import secrets
from datetime import date
from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for
from database import get_db
from models.complaint import CATEGORIES, STAGES, find_public_id, history
from routes.auth import login_required

bp = Blueprint("complaint", __name__, url_prefix="/complaint")


def user_complaint(public_id):
    complaint = find_public_id(public_id)
    if complaint is None:
        abort(404)
    if g.user["role"] != "admin" and complaint["user_id"] != g.user["id"]:
        abort(403)
    return complaint


@bp.route("/new", methods=["GET", "POST"])
@login_required
def new():
    if g.user["role"] != "user":
        abort(403)
    if request.method == "POST":
        ai_system = request.form.get("ai_system", "").strip()
        organization = request.form.get("organization", "").strip()
        category = request.form.get("category", "")
        description = request.form.get("description", "").strip()
        incident_date = request.form.get("incident_date", "")
        expected = request.form.get("expected_resolution", "").strip()
        errors = []
        if not 2 <= len(ai_system) <= 150:
            errors.append("AI system name must be 2–150 characters.")
        if len(organization) > 150:
            errors.append("Organization name must be 150 characters or fewer.")
        if category not in CATEGORIES:
            errors.append("Select a valid category.")
        if not 20 <= len(description) <= 5000:
            errors.append("Description must be 20–5000 characters.")
        try:
            incident = date.fromisoformat(incident_date)
            if incident > date.today():
                errors.append("Incident date cannot be in the future.")
        except ValueError:
            errors.append("Enter a valid incident date.")
        if not 10 <= len(expected) <= 2000:
            errors.append("Expected resolution must be 10–2000 characters.")
        if request.form.get("consent") != "on":
            errors.append("Please confirm the accuracy statement.")
        if not errors:
            db = get_db()
            public_id = f"EAI-{date.today().year}-{secrets.token_hex(6).upper()}"
            cursor = db.execute("""INSERT INTO complaints
                (complaint_id, user_id, ai_system, organization, category, description, incident_date, expected_resolution)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (public_id, g.user["id"], ai_system, organization, category, description, incident_date, expected))
            db.execute("""INSERT INTO complaint_history (complaint_id, old_status, new_status, new_stage)
                VALUES (?, NULL, 'Submitted', 'Complaint Submitted')""", (cursor.lastrowid,))
            db.commit()
            return redirect(url_for("complaint.success", public_id=public_id))
        for error in errors:
            flash(error, "danger")
    return render_template("complaint_form.html", today=date.today().isoformat())


@bp.get("/success/<public_id>")
@login_required
def success(public_id):
    complaint = user_complaint(public_id)
    return render_template("complaint_success.html", complaint=complaint)


@bp.get("/track")
@login_required
def track():
    public_id = request.args.get("id", "").strip().upper()
    if public_id:
        return redirect(url_for("complaint.detail", public_id=public_id))
    rows = get_db().execute(
        "SELECT complaint_id, ai_system, category, status, updated_at FROM complaints WHERE user_id = ? ORDER BY id DESC",
        (g.user["id"],)
    ).fetchall() if g.user["role"] == "user" else []
    return render_template("complaint_tracking.html", complaints=rows)


@bp.get("/<public_id>")
@login_required
def detail(public_id):
    complaint = user_complaint(public_id)
    events = history(complaint["id"])
    completed = {event["new_stage"] for event in events}
    return render_template("complaint_detail.html", complaint=complaint, events=events,
                           stages=STAGES, completed=completed)
