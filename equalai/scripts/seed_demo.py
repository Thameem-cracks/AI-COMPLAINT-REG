"""Add fictional demonstration records to a local database."""
import sys
from datetime import date, timedelta
from pathlib import Path
from werkzeug.security import generate_password_hash

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import create_app
from database import get_db
from models.complaint import CATEGORIES


def main():
    app = create_app()
    with app.app_context():
        db = get_db()
        if db.execute("SELECT 1 FROM users WHERE email = ?", ("demo1@example.test",)).fetchone():
            print("Demo records already present; nothing added.")
            return
        user_ids = []
        for number in range(1, 6):
            cursor = db.execute("INSERT INTO users (full_name, email, password_hash) VALUES (?, ?, ?)",
                                (f"Demo Person {number} (fictional)", f"demo{number}@example.test",
                                 generate_password_hash("EqualAI-Demo-2026!")))
            user_ids.append(cursor.lastrowid)
        for number in range(1, 11):
            status = ("Submitted", "Under Review", "Resolved", "Rejected")[((number - 1) % 4)]
            stage = "Complaint Submitted" if status == "Submitted" else "Initial Review" if status == "Under Review" else "Final Decision"
            response = "" if status in ("Submitted", "Under Review") else (
                "Fictional demo outcome: the concern was reviewed and an explanation was sent." if status == "Resolved"
                else "Fictional demo outcome: the available information did not support this complaint; the reviewer explained the reason.")
            created = (date.today() - timedelta(days=number * 12)).isoformat() + " 10:00:00"
            cursor = db.execute("""INSERT INTO complaints
                (complaint_id, user_id, ai_system, organization, category, description, incident_date,
                 expected_resolution, status, review_stage, admin_response, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (f"EAI-DEMO-{number:03d}", user_ids[(number - 1) % 5], f"Fictional AI System {number}",
                 "Demo Organization (fictional)", CATEGORIES[(number - 1) % len(CATEGORIES)],
                 "Fictional demonstration complaint. A simulated decision may need human review.",
                 (date.today() - timedelta(days=number * 13)).isoformat(),
                 "Please review this fictional outcome and provide an explanation.",
                 status, stage, response, created, created))
            pk = cursor.lastrowid
            db.execute("""INSERT INTO complaint_history
                (complaint_id, old_status, new_status, new_stage, admin_note, changed_at)
                VALUES (?, NULL, 'Submitted', 'Complaint Submitted', 'Fictional demonstration data', ?)""", (pk, created))
            if status != "Submitted":
                db.execute("""INSERT INTO complaint_history
                    (complaint_id, old_status, new_status, old_stage, new_stage, admin_note, changed_at)
                    VALUES (?, 'Submitted', 'Under Review', 'Complaint Submitted', 'Initial Review',
                    'Fictional initial review', ?)""", (pk, created))
            if status in ("Resolved", "Rejected"):
                db.execute("""INSERT INTO complaint_history
                    (complaint_id, old_status, new_status, old_stage, new_stage, admin_note, changed_at)
                    VALUES (?, 'Under Review', ?, 'Initial Review', 'Final Decision',
                    'Fictional final decision', ?)""", (pk, status, created))
        db.commit()
    print("Added 5 fictional users and 10 fictional complaints.")


if __name__ == "__main__":
    main()
