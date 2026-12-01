# EqualAI — AI Complaint Registration and Equality Monitoring System

EqualAI is a responsive Flask and SQLite college project for recording concerns about AI-assisted decisions. A registered person can submit a complaint, receive a unique reference, see recorded review stages, and read an administrator's response. An administrator can review submissions, update status and progress, search records, inspect charts, and export a CSV report.

**A complaint is a concern for human review, not proof of discrimination.** This is a demonstration, not an official complaint service or legal advice. The “2026 Council of Europe Recommendation on Equality and AI: Engineering Implementation” is used as the project brief's case study framing; EqualAI does not claim Council of Europe endorsement.

## Objectives and features

- Make it easy to describe and track a concern about an AI system.
- Keep each person's complaint details private from other users.
- Give administrators a documented, human-led review workflow.
- Show category, status, and monthly statistics from SQLite data.
- Provide accessible, responsive pages for desktop and mobile.

The stack is HTML5, CSS3, JavaScript, Bootstrap 5, Bootstrap Icons, Flask, Jinja2, Flask-WTF, SQLite, and Chart.js. Bootstrap, icons, and Chart.js load from CDNs, so those visual assets require an internet connection. The application logic and data work locally.

## Project layout

```text
equalai/
├── app.py                 Flask application factory and routes registration
├── config.py              Local configuration and secret key
├── database.py            SQLite connection and schema
├── models/                User and complaint lookups/constants
├── routes/                Authentication, user, complaint, admin routes
├── templates/             Jinja2 pages
├── static/css/            Custom responsive styling
├── static/js/             Admin form behavior and charts
├── scripts/               Database, admin, and optional demo setup
├── tests/                 Workflow tests
└── instance/              Local SQLite database and secret key
```

## Setup and run

Run commands from the `equalai` folder. Python 3.10 or newer is recommended.

```powershell
python -m venv venv
```

On Windows:

```powershell
venv\Scripts\activate
```

On macOS or Linux, use `source venv/bin/activate` instead. Install dependencies:

```powershell
pip install -r requirements.txt
```

Initialize the database:

```powershell
python scripts/init_db.py
```

Create an administrator. The script prompts for an email, name, and password of at least 12 characters and hashes the password before saving it:

```powershell
python scripts/create_admin.py
```

For a **local demo only**, enter these example credentials when prompted:

```text
Email: admin@example.test
Name: Demo Administrator
Password: EqualAI-Admin-2026!
```

These values are examples for local setup; no administrator account or password is embedded in production source code. Change them for any shared installation. The script also accepts `EQUALAI_ADMIN_EMAIL`, `EQUALAI_ADMIN_NAME`, and `EQUALAI_ADMIN_PASSWORD` environment variables for unattended setup.

Optionally insert 5 fictional users and 10 fictional complaints:

```powershell
python scripts/seed_demo.py
```

Demo user login: `demo1@example.test` / `EqualAI-Demo-2026!` (and `demo2` through `demo5`). All seeded names, organizations, systems, narratives, and outcomes are explicitly fictional. Seeding is optional and safe to run more than once.

Start the server:

```powershell
python app.py
```

Open <http://127.0.0.1:5000>. User login is at `/login`; the separate administrator login is at `/admin/login`.

## Try the workflows

1. Register at `/register`, log in, and open `/dashboard`.
2. Submit at `/complaint/new`. Save the displayed `EAI-...` reference.
3. Open `/complaint/track` or select the case on your dashboard.
4. Log out, then log in at `/admin/login` with the administrator you created.
5. Open `/admin/complaints`, search or filter, and select a case.
6. Change the status, select the actual review stage, add a response, and save. A rejection requires an explanation.
7. Visit `/admin/dashboard` for SQLite-based charts and `/admin/reports` to download CSV.
8. Log out and return as the original user to view the status history and response.

## Security and deployment notes

Passwords use Werkzeug hashes. Sessions are signed with a secret stored locally in `instance/.secret_key`, unless `EQUALAI_SECRET_KEY` is provided. POST forms use Flask-WTF CSRF tokens. SQL values use parameters. User and admin routes check role and complaint ownership. The CSV export escapes spreadsheet formula prefixes. The SQLite database and local secret are excluded from Git.

For HTTPS hosting, set `EQUALAI_HTTPS=1` so session cookies use the Secure attribute. Before real-world use, supply a production secret, HTTPS, operator contact details, retention policy, backups, rate limiting, monitoring, and a full privacy notice. This demo intentionally has no attachment upload.

To run the included workflow tests:

```powershell
python -m unittest discover -s tests -v
```

## Screenshots

After starting the app, capture the home page, user dashboard, complaint tracking page, admin dashboard, and reports page for your project report. Screenshots are not bundled because they would contain installation-specific data.
