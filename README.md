# BOOKNEST — Smart Digital Library

**Discover. Read. Connect.**

A modular Flask + MySQL digital library application. This repository is being developed in staged increments; the current baseline includes Stage 1 (project initialization) and Stage 2 (MySQL configuration and core database models).

## Requirements
- Python 3.11+
- MySQL 8.x
- pip and a virtual environment

## Quick start

```bash
# Windows PowerShell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and set a strong `SECRET_KEY` and your MySQL connection values. Create the database once in MySQL:

```sql
CREATE DATABASE booknest_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
```

Then run:

```bash
flask --app run.py run --debug
```

Open http://127.0.0.1:5000/health to verify the application is running.

## Stage 2 — MySQL and models

See [`database/README.md`](database/README.md) for MySQL 8.x account setup and the Flask-Migrate commands. The schema includes users, books, authors, categories, reading progress, bookmarks, reading lists, reviews, recommendations, and reading challenges. The app stores PDF paths in MySQL; PDF files are stored separately on disk.

Run the initial migration only after configuring `.env` and installing the requirements:

```bash
flask --app run.py db init
flask --app run.py db migrate -m "Create BOOKNEST core schema"
flask --app run.py db upgrade
```

## Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
flask --app run.py run --debug
```

## MySQL URL

The app builds the SQLAlchemy URL from separate environment variables. Do not commit `.env`.
Use a dedicated MySQL application account with only the privileges needed by the app and migrations.

## Project structure

```text
booknest/
├── app/
│   ├── __init__.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── catalog.py
│   │   ├── reading.py
│   │   └── community.py
│   ├── config.py
│   ├── extensions.py
│   ├── routes/
│   │   └── main.py
│   ├── templates/
│   │   └── base.html
│   └── static/
│       ├── css/
│       │   └── style.css
│       └── js/
│           └── app.js
├── database/
│   ├── create_database.sql
│   └── README.md
├── tests/
│   ├── test_health.py
│   └── test_models.py
├── .env.example
├── .gitignore
├── requirements.txt
└── run.py
```

## Security notes
- Secrets and database credentials belong in `.env`, never in source control.
- Production must use `FLASK_DEBUG=0`, HTTPS, secure cookies, and a production WSGI server.
- The development server is for local development only.
- Database credentials are loaded from `.env`; SQLAlchemy models use MySQL-compatible constraints and relationships. Use Flask-Migrate for all schema changes. Review generated migration scripts before applying them.

## Stage status
- [x] Stage 1: project initialization and environment setup
- [x] Stage 2: MySQL configuration and database models
- [ ] Stage 3: authentication and user management
- [ ] Stage 4: landing page and book discovery
- [ ] Stage 5: user dashboard and reading lists
- [ ] Stage 6: online PDF reader
- [ ] Stage 7: community and reviews
- [ ] Stage 8: admin dashboard
- [ ] Stage 9: security testing and responsive optimization
- [ ] Stage 10: documentation and deployment preparation
