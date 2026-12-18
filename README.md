# InterViva AI

AI-based personalised interview preparation and performance assessment system (Final Year Project, University of Lahore).

React + Vite frontend, Django REST Framework backend, JWT authentication, SQLite by default (PostgreSQL/MySQL by configuration).
Full write-up: `InterViva_AI_Project_Documentation.docx`.

```
InterViva_AI/
  frontend/   React 18 + Vite app (top navigation, 12 pages)
  backend/    Django 5 + DRF (accounts, questions, interviews, assessments, analytics)
  InterViva_AI_Project_Documentation.docx
```

## Run it on Windows 10 in VS Code

Install **Python 3.10+** (tick "Add python.exe to PATH") and **Node.js 18+ LTS**. Open the project folder in VS Code.

**Quick way:** double-click `setup_windows.bat` once, then `start_backend.bat` and `start_frontend.bat` (two windows).

**Manual way** (two VS Code terminals):

```bat
:: Terminal 1 - backend
cd backend
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py runserver
```

```bat
:: Terminal 2 - frontend
cd frontend
npm install
copy .env.example .env
npm run dev
```

Open **http://localhost:5173**, click Register, and start an interview. API health check: http://127.0.0.1:8000/api/health/

If PowerShell blocks `venv\Scripts\activate`, run `Set-ExecutionPolicy -Scope Process Bypass` first or use Command Prompt.
Password-reset emails are printed in the backend terminal unless you configure SMTP in `backend/.env`.

## Database

`backend/db.sqlite3` is included (88 questions + demo account `demo@interviva.local` / `Demo-Pass-2026!`). See `DATABASE_GUIDE.md` for how it was made, how to rebuild it and how to view it.

## Features

- Sticky top navigation (Home, Dashboard, Practice Interview, Interview History, Progress & Analytics, Question Bank, About), working search, notifications, light/dark theme, profile menu, mobile menu.
- Registration, login, JWT refresh, logout (token blacklist), forgot/reset password, protected routes.
- Interview setup (role, industry, level, education, skills, type, difficulty, count, duration), six interview types.
- Session: one question at a time, timer, progress, autosave to the backend, resume later.
- Report: overall + five dimension scores, strengths, weaknesses, recommendations, question-by-question feedback, improved answers, print/PDF.
- History with search/filter/sort/delete, analytics (trend, weekly/monthly, completion, skills), 88-question searchable bank (public).
- Profile (with picture), settings (password, notifications, theme, privacy, delete account).

## AI vs rule-based feedback (always labelled)

- **No AI key configured (default):** a deterministic, explainable rubric scores each answer. Reports say *"Rule-based evaluator (not AI)"*.
- **AI configured:** set in `backend/.env` (any OpenAI-compatible API):

  ```
  AI_API_KEY=sk-...
  AI_BASE_URL=https://api.openai.com/v1
  AI_MODEL=gpt-4o-mini
  ```

  Restart the backend; `/api/health/` shows `"ai_configured": true`. If the provider fails, the system falls back automatically and says so in the report. Keys never reach the browser. Users can disable AI processing in Settings > Privacy.

## Tests

```bat
cd backend && python manage.py test        :: 23 tests
cd frontend && npm test                    :: UI journey against the running backend (skips if backend is down)
cd frontend && npm run build               :: production build
```

## Honest status

Verified here: backend tests, production build, and an automated UI journey (register, set up, answer, report, history, analytics, question bank, profile, logout) against a live Django server.
**Not verified:** a live AI provider (mocked in tests only), PostgreSQL/MySQL, and visual review in a real browser (none was available). Please check the layout in your browser.
Tokens are stored in localStorage (documented trade-off). Notification preferences are saved but no scheduled emails are sent yet.
