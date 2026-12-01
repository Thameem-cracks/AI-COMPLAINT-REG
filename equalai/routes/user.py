from flask import Blueprint, g, render_template
from database import get_db
from routes.auth import login_required

bp = Blueprint("user", __name__)


@bp.get("/")
def home():
    db = get_db()
    counts = {row["status"]: row["count"] for row in db.execute(
        "SELECT status, COUNT(*) AS count FROM complaints GROUP BY status")}
    return render_template("index.html", total=sum(counts.values()),
                           pending=counts.get("Submitted", 0) + counts.get("Under Review", 0),
                           resolved=counts.get("Resolved", 0))


@bp.get("/dashboard")
@login_required
def dashboard():
    if g.user["role"] == "admin":
        from flask import redirect, url_for
        return redirect(url_for("admin.dashboard"))
    complaints = get_db().execute(
        "SELECT * FROM complaints WHERE user_id = ? ORDER BY created_at DESC, id DESC", (g.user["id"],)
    ).fetchall()
    counts = {s: sum(c["status"] == s for c in complaints) for s in ("Submitted", "Under Review", "Resolved")}
    return render_template("dashboard.html", complaints=complaints, counts=counts)


@bp.get("/equality")
def equality():
    return render_template("equality.html")


@bp.get("/about")
def about():
    return render_template("info.html", title="About EqualAI", heading="A clear path to human review",
                           paragraphs=["EqualAI is a demonstration platform for recording concerns about AI-assisted decisions. It gives people a complaint reference, a private status page, and a record of administrator updates.",
                                       "A submitted concern is not a finding of discrimination. Each case needs careful human review and appropriate evidence."])


@bp.get("/contact")
def contact():
    return render_template("info.html", title="Contact", heading="Contact the project team",
                           paragraphs=["This college project is a local demonstration. To get support, contact the person or institution running this installation.",
                                       "For an urgent or real-world dispute, use the relevant organization's official appeal or complaint channel."])


@bp.get("/privacy")
def privacy():
    return render_template("info.html", title="Privacy Policy", heading="Privacy in this demonstration",
                           paragraphs=["Accounts and complaints are stored in a local SQLite database. Only the account holder and administrators can view a complaint. Administrators can record responses and status changes.",
                                       "Do not submit sensitive real-world information to a public demonstration installation. The operator is responsible for hosting security, backups, retention, and a complete privacy notice before real use."])
