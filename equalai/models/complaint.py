from database import get_db


CATEGORIES = (
    "Gender Discrimination", "Racial or Ethnic Discrimination", "Disability Discrimination",
    "Age Discrimination", "Unfair Recruitment Decisions", "Unfair Loan or Financial Decisions",
    "Biased Facial Recognition", "Privacy Concerns", "Lack of AI Transparency", "Other",
)
STATUSES = ("Submitted", "Under Review", "Resolved", "Rejected")
STAGES = ("Complaint Submitted", "Initial Review", "Under Investigation", "Final Decision")


def find_public_id(public_id):
    return get_db().execute(
        "SELECT c.*, u.full_name, u.email FROM complaints c JOIN users u ON u.id = c.user_id WHERE c.complaint_id = ?",
        (public_id,),
    ).fetchone()


def history(complaint_pk):
    return get_db().execute(
        "SELECT * FROM complaint_history WHERE complaint_id = ? ORDER BY id ASC", (complaint_pk,)
    ).fetchall()
