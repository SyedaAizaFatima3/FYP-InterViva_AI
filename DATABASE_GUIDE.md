# InterViva AI - Database guide

## What is included
- `backend/db.sqlite3` - a ready-made SQLite database (tables + 88 questions + one demo account).
- `database/schema.sql` - the table definitions as plain SQL (for viewing or for the report).
- `backend/*/migrations/` - the source of truth: Django builds the database from these files.

Demo login (sample data, scored by the rule-based evaluator, not AI):
`demo@interviva.local` / `Demo-Pass-2026!`  (5 sample interviews so charts are not empty).
Delete `backend/db.sqlite3` and run the steps below if you want a clean, empty database.

## How it was made
1. Models are written in Python (`backend/<app>/models.py`): UserProfile, Notification, QuestionBank, Interview,
   InterviewQuestion, InterviewAnswer, AnswerAssessment, PerformanceReport, UserProgress (+ Django's own User).
2. `python manage.py makemigrations` turned the models into migration files.
3. `python manage.py migrate` created `db.sqlite3` and applied them. A data migration
   (`questions/migrations/0002_seed_question_bank.py`) inserted the 88 questions from `questions/seed_data.py`.
4. `python manage.py seed_demo` created the demo user and 5 interviews through the real API.

## Create it yourself on Windows
```bat
cd backend
venv\Scripts\activate
del db.sqlite3
python manage.py migrate
python manage.py seed_demo        :: optional demo account
python manage.py createsuperuser  :: optional, for /admin/
python manage.py runserver
```

## Look inside the database
- Django admin: http://127.0.0.1:8000/admin/ (after `createsuperuser`).
- VS Code: install the "SQLite Viewer" extension and open `backend/db.sqlite3`; or use DB Browser for SQLite (free).
- Command line: `python manage.py dbshell`.

## Switch to MySQL or PostgreSQL
Create an empty database, install the driver (`mysqlclient` or `psycopg2-binary`), set in `backend/.env`:
`DB_ENGINE=mysql` (or `postgres`), `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`, then run `python manage.py migrate`
(this also loads the questions). These two engines were not tested.

## Tables
| Table | Purpose |
|---|---|
| auth_user | Accounts (email is the username, password stored hashed) |
| accounts_userprofile / accounts_notification | Profile, settings, notifications |
| questions_questionbank | The 88 library questions |
| interviews_interview / _interviewquestion / _interviewanswer | Sessions, their questions, the user's answers |
| assessments_answerassessment / _performancereport | Per-answer and overall scores and feedback |
| analytics_userprogress | Per-skill running figures, recomputed from reports |
