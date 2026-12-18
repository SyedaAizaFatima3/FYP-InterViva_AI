# InterViva AI — Interview Preparation

React + Vite frontend for a personalized interview preparation and reflection platform.

## Run locally

Requirements: Node.js 18+ and npm.

```bash
npm install
npm run dev
```

Open the local URL printed by Vite. To verify a production bundle:

```bash
npm run build
npm run preview
```

## Current frontend functionality

- Public landing page, sign up, sign in, and password-reset request page.
- Protected application routes with local preview session state.
- Editable profile with skills, projects, certifications, education, and career goals.
- Interview setup with role, company, industry, experience, interview type, difficulty, question count, duration, categories, and optional job description.
- Session navigation, word/character counters, browser-session answer persistence, elapsed timer, and finish confirmation.
- Reflection report and printable/save-as-PDF browser output.
- Search, notification center, history filters/sorting/deletion, progress charts, theme preferences, and responsive layouts.
- API service scaffolding for Django REST Framework and JWT.

## Honest assessment boundary

The local report's demo indicator is calculated from answer completion and answer length. It is **not** an AI assessment and cannot determine technical correctness, clarity, professionalism, or interview readiness. The local question bank uses role/type-focused prompts; deeper profile/job-description-based generation requires the backend.

## Django integration

Set `VITE_API_BASE_URL` in a local `.env` file, for example:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000/api
```

The frontend API service currently expects these endpoint patterns (adapt names and payload fields to your Django implementation):

- `POST /auth/token/` — JWT access/refresh tokens
- `POST /auth/register/` — create user
- `POST /auth/password-reset/` — request reset instructions
- `POST /interviews/generate-questions/` — role/profile/job-description-aware question generation
- `POST /interviews/` — persist interview session
- `POST /assessments/` — server-side rubric-based assessment

Store model-provider keys only on the backend. Add serializer validation, permissions, token refresh/expiry handling, and database persistence before production. The local preview auth state is for interface development only; it is not secure authentication and local browser data is not synced across devices.

## Main structure

```text
src/
  components/    Shared navigation, layout, stat cards
  context/       Application state and local persistence
  data/          Local role/type question bank
  pages/         Landing, auth, dashboard, profile, interview, report, history, analytics, settings
  services/      Django API request and endpoint scaffolding
  utils/         Transparent demo assessment formula
```
