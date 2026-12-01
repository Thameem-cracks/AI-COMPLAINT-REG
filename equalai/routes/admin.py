import csv
import io
from flask import Blueprint, Response, abort, flash, redirect, render_template, request, url_for
from database import get_db
from models.complaint import CATEGORIES, STAGES, STATUSES, find_public_id, history
from routes.auth import admin_required

bp = Blueprint("admin", __name__, url_prefix="/admin")


def analytics():
    db = get_db()
    total = db.execute("SELECT COUNT(*) FROM complaints").fetchone()[0]
    categories = [dict(row) for row in db.execute("SELECT category AS label, COUNT(*) AS count FROM complaints GROUP BY category ORDER BY count DESC")]
    statuses = [dict(row) for row in db.execute("SELECT status AS label, COUNT(*) AS count FROM complaints GROUP BY status")]
    months = [dict(row) for row in db.execute("SELECT substr(created_at, 1, 7) AS label, COUNT(*) AS count FROM complaints GROUP BY substr(created_at, 1, 7) ORDER BY label")]
    counts = {row["label"]: row["count"] for row in statuses}
    return total, categories, statuses, months, counts


@bp.get("/dashboard")
@admin_required
def dashboard():
    total, categories, statuses, months, counts = analytics()
    recent = get_db().execute("""SELECT c.*, u.full_name FROM complaints c JOIN users u ON u.id = c.user_id
        ORDER BY c.created_at DESC, c.id DESC LIMIT 6""").fetchall()
    return render_template("admin_dashboard.html", total=total, categories=categories,
                           status_data=statuses, months=months, counts=counts, recent=recent)


@bp.get("/complaints")
@admin_required
def complaints():
    search = request.args.get("q", "").strip()[:100]
    category = request.args.get("category", "")
    status = request.args.get("status", "")
    direction = request.args.get("sort", "newest")
    conditions, params = [], []
    if search:
        escaped = search.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        conditions.append("(c.complaint_id LIKE ? ESCAPE '\\' OR c.ai_system LIKE ? ESCAPE '\\' OR u.full_name LIKE ? ESCAPE '\\')")
        params.extend([f"%{escaped}%"] * 3)
    if category in CATEGORIES:
        conditions.append("c.category = ?")
        params.append(category)
    if status in STATUSES:
        conditions.append("c.status = ?")
        params.append(status)
    where = " WHERE " + " AND ".join(conditions) if conditions else ""
    order = "ASC" if direction == "oldest" else "DESC"
    rows = get_db().execute("""SELECT c.*, u.full_name FROM complaints c JOIN users u ON u.id = c.user_id"""
                            + where + f" ORDER BY c.created_at {order}, c.id {order}", params).fetchall()
    return render_template("admin_complaints.html", complaints=rows, search=search,
                           selected_category=category, selected_status=status, sort=direction)


@bp.route("/complaints/<public_id>", methods=["GET", "POST"])
@admin_required
def complaint_detail(public_id):
    complaint = find_public_id(public_id)
    if complaint is None:
        abort(404)
    if request.method == "POST":
        status = request.form.get("status", "")
        stage = request.form.get("review_stage", "")
        response = request.form.get("admin_response", "").strip()
        note = request.form.get("admin_note", "").strip()
        valid_stages = {
            "Submitted": ("Complaint Submitted",),
            "Under Review": ("Initial Review", "Under Investigation"),
            "Resolved": ("Final Decision",),
            "Rejected": ("Final Decision",),
        }
        errors = []
        if status not in STATUSES or stage not in valid_stages.get(status, ()):
            errors.append("Choose a valid status and progress stage combination.")
        if len(response) > 5000 or len(note) > 2000:
            errors.append("Response or note is too long.")
        if status == "Rejected" and len(response) < 10:
            errors.append("Explain the rejection in the administrator response (at least 10 characters).")
        if status in ("Resolved", "Rejected") and not response:
            errors.append("A final decision needs an administrator response.")
        if not errors:
            changed = (status != complaint["status"] or stage != complaint["review_stage"] or response != complaint["admin_response"] or bool(note))
            if changed:
                db = get_db()
                db.execute("""UPDATE complaints SET status = ?, review_stage = ?, admin_response = ?,
                    updated_at = strftime('%Y-%m-%d %H:%M:%f', 'now') WHERE id = ?""",
                    (status, stage, response, complaint["id"]))
                db.execute("""INSERT INTO complaint_history
                    (complaint_id, old_status, new_status, old_stage, new_stage, admin_note, changed_at)
                    VALUES (?, ?, ?, ?, ?, ?, strftime('%Y-%m-%d %H:%M:%f', 'now'))""",
                    (complaint["id"], complaint["status"], status, complaint["review_stage"], stage, note))
                db.commit()
            flash("Complaint updated.", "success")
            return redirect(url_for("admin.complaint_detail", public_id=public_id))
        for error in errors:
            flash(error, "danger")
    return render_template("admin_complaint_detail.html", complaint=complaint, events=history(complaint["id"]), stages=STAGES)


@bp.get("/users")
@admin_required
def users():
    rows = get_db().execute("""SELECT u.id, u.full_name, u.email, u.role, u.created_at,
        COUNT(c.id) AS complaint_count FROM users u LEFT JOIN complaints c ON c.user_id = u.id
        GROUP BY u.id ORDER BY u.created_at DESC, u.id DESC""").fetchall()
    return render_template("admin_users.html", users=rows)


@bp.get("/reports")
@admin_required
def reports():
    total, categories, statuses, months, counts = analytics()
    return render_template("admin_reports.html", total=total, categories=categories, status_data=statuses, months=months)


def safe_csv(value):
    value = "" if value is None else str(value)
    return "'" + value if value.lstrip().startswith(("=", "+", "-", "@")) else value


@bp.get("/reports/download")
@admin_required
def download_report():
    rows = get_db().execute("""SELECT c.complaint_id, u.full_name, u.email, c.ai_system, c.organization,
        c.category, c.description, c.incident_date, c.expected_resolution, c.status, c.review_stage,
        c.admin_response, c.created_at, c.updated_at FROM complaints c JOIN users u ON u.id = c.user_id
        ORDER BY c.created_at DESC, c.id DESC""").fetchall()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(("Complaint ID", "User", "Email", "AI System", "Organization", "Category",
                     "Description", "Incident Date", "Expected Resolution", "Status", "Progress Stage",
                     "Administrator Response", "Submitted At", "Updated At"))
    for row in rows:
        writer.writerow([safe_csv(value) for value in row])
    return Response("\ufeff" + output.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=equalai-complaints.csv"})
