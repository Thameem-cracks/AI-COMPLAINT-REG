import re
import tempfile
import unittest
from pathlib import Path
from werkzeug.security import generate_password_hash

from app import create_app
from database import get_db


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.app = create_app({"TESTING": True, "DATABASE": str(Path(self.temp.name) / "test.sqlite"), "SECRET_KEY": "test-only-key"})
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp.cleanup()

    def post(self, path, data):
        page = self.client.get(path)
        match = re.search(r'name="csrf_token" value="([^"]+)"', page.get_data(as_text=True))
        if match is None:
            match = re.search(r'name="csrf_token" value="([^"]+)"', self.client.get("/").get_data(as_text=True))
        token = match.group(1)
        return self.client.post(path, data={**data, "csrf_token": token}, follow_redirects=True)

    def login(self, email="alex@example.test", password="securepass123"):
        return self.post("/login", {"email": email, "password": password})

    def register(self, name="Alex Example", email="alex@example.test"):
        return self.post("/register", {"full_name": name, "email": email,
                                        "password": "securepass123", "confirm_password": "securepass123"})

    def test_user_and_admin_workflow(self):
        self.assertEqual(self.client.get("/complaint/new").status_code, 302)
        self.assertIn("Account created", self.register().get_data(as_text=True))
        self.assertIn("already exists", self.register().get_data(as_text=True))
        self.assertIn("Welcome back, Alex Example!", self.login().get_data(as_text=True))
        complaint = self.post("/complaint/new", {
            "ai_system": "Recruitment Assistant", "organization": "Example Co",
            "category": "Unfair Recruitment Decisions", "description": "My application was rejected without a clear explanation.",
            "incident_date": "2020-01-02", "expected_resolution": "Please review the decision.", "consent": "on",
        })
        body = complaint.get_data(as_text=True)
        public_id = re.search(r"EAI-\d{4}-[A-F0-9]{12}", body).group(0)
        self.assertIn(public_id, self.client.get("/dashboard").get_data(as_text=True))
        self.assertIn("Awaiting update", self.client.get(f"/complaint/{public_id}").get_data(as_text=True))
        self.post("/logout", {})
        self.register("Second User", "second@example.test")
        self.login("second@example.test")
        self.assertEqual(self.client.get(f"/complaint/{public_id}").status_code, 403)
        self.assertNotIn(public_id, self.client.get("/dashboard").get_data(as_text=True))
        self.post("/logout", {})
        with self.app.app_context():
            db = get_db()
            db.execute("INSERT INTO users (full_name, email, password_hash, role) VALUES (?, ?, ?, 'admin')",
                       ("Admin", "admin@example.test", generate_password_hash("adminsecure123")))
            db.commit()
        self.assertEqual(self.post("/admin/login", {"email": "admin@example.test", "password": "adminsecure123"}).status_code, 200)
        self.assertIn(public_id, self.client.get("/admin/complaints?q=Recruitment").get_data(as_text=True))
        self.assertNotIn(public_id, self.client.get("/admin/complaints?status=Resolved").get_data(as_text=True))
        update = self.post(f"/admin/complaints/{public_id}", {"status": "Under Review", "review_stage": "Under Investigation",
                            "admin_response": "We are checking the decision.", "admin_note": "Investigation opened."})
        self.assertIn("Complaint updated", update.get_data(as_text=True))
        self.assertIn("Under Review", self.client.get("/admin/dashboard").get_data(as_text=True))
        self.assertIn(public_id, self.client.get("/admin/reports/download").get_data(as_text=True))
        self.post("/logout", {})
        self.login()
        tracked = self.client.get(f"/complaint/{public_id}").get_data(as_text=True)
        self.assertIn("Investigation opened.", tracked)
        self.assertIn("We are checking the decision.", tracked)

    def test_csrf_and_rejection_reason(self):
        self.register()
        self.login()
        self.assertEqual(self.client.post("/complaint/new", data={}).status_code, 400)
        with self.app.app_context():
            db = get_db()
            uid = db.execute("SELECT id FROM users WHERE email = ?", ("alex@example.test",)).fetchone()[0]
            db.execute("""INSERT INTO complaints (complaint_id, user_id, ai_system, category, description,
                incident_date, expected_resolution) VALUES (?, ?, ?, ?, ?, ?, ?)""",
                ("EAI-TEST-1", uid, "Test System", "Other", "A long enough description of the concern.",
                 "2020-01-01", "Please provide an explanation."))
            db.execute("INSERT INTO users (full_name, email, password_hash, role) VALUES (?, ?, ?, 'admin')",
                       ("Admin", "admin@example.test", generate_password_hash("adminsecure123")))
            db.commit()
        self.post("/logout", {})
        self.post("/admin/login", {"email": "admin@example.test", "password": "adminsecure123"})
        response = self.post("/admin/complaints/EAI-TEST-1", {"status": "Rejected", "review_stage": "Final Decision",
                                                       "admin_response": "No", "admin_note": ""})
        self.assertIn("Explain the rejection", response.get_data(as_text=True))
        with self.app.app_context():
            self.assertEqual(get_db().execute("SELECT status FROM complaints WHERE complaint_id = ?", ("EAI-TEST-1",)).fetchone()[0], "Submitted")


if __name__ == "__main__":
    unittest.main()
