# DELVE

**From Curiosity to Clarity.**

DELVE is a minimalistic, single-user, AI-powered educational quiz platform built with **Flask**, **MySQL**, **Jinja2**, **Bootstrap 5**, and **vanilla JavaScript**. It helps university students, independent learners, researchers, and professionals practise through two focused workflows: curated quizzes drawn from a built-in bioscience question bank and custom quizzes generated directly from uploaded study documents on any subject.

---

## Table of Contents

1. [Overview & Quiz Modes](#overview--quiz-modes)
2. [Key Features](#key-features)
3. [Technology Stack](#technology-stack)
4. [Project Architecture](#project-architecture)
5. [Route Reference](#route-reference)
6. [Database Schema & Migrations](#database-schema--migrations)
7. [Document Processing & AI Generation Pipeline](#document-processing--ai-generation-pipeline)
8. [Frontend Design System & Accessibility](#frontend-design-system--accessibility)
9. [Environment Variables](#environment-variables)
10. [Local Setup & Running](#local-setup--running)
11. [Current Limitations & Known Notes](#current-limitations--known-notes)

---

## Overview & Quiz Modes

DELVE separates quiz practice into two modes that share the same session lifecycle, grading engine, results review, and history tracking:

### Mode A — Built-in Quiz Bank
- Generates quizzes from active records stored in the `questions` MySQL table (`is_active = True`).
- Randomly selects questions using SQL `ORDER BY RAND()` limited to the requested count.
- **Categories** (`QUIZ_CATEGORIES` in `app/quizzes/routes.py`):
  1. `Genetics`
  2. `Molecular Biology`
  3. `Microbiology`
  4. `Biochemistry`
  5. `Bioinformatics`
- **Question counts** (`QUESTION_COUNTS`): `10`, `20`, or `30`.
- Saved in `quiz_sessions` with `source_type = "built_in"` and `source_filename = None`.

### Mode B — Document-Based AI Quizzes
- Accepts **one study document per quiz** covering **any subject** (not limited to biotechnology).
- **Supported formats:** `.pdf`, `.docx`, `.txt`.
- **Question counts:** `10`, `20`, or `30`.
- Extracts readable text server-side, sends it to **Groq** (`openai/gpt-oss-120b`) with strict JSON schema structured output, validates the response, stores the session in `quiz_sessions`, and redirects directly to the quiz attempt page.
- Saved in `quiz_sessions` with `source_filename` sanitized via `werkzeug.utils.secure_filename` and `source_type` set to the uppercase file extension (`PDF`, `DOCX`, or `TXT`).

---

## Key Features

- **User Authentication:** Registration, login, and POST-only logout powered by **Flask-Login** and **Werkzeug** password hashing (`generate_password_hash` / `check_password_hash`).
- **Workspace Dashboard:** Authenticated landing hub displaying account identity (`username`, `email`) and direct navigation to Built-in Quizzes, Document Quiz upload, and Quiz History.
- **Built-in Quiz Configuration:** Category and question-count selection (`10`, `20`, `30`) with a live summary panel and form-contract-safe native radio inputs.
- **Document Upload Interface:** Drag-and-drop and click/keyboard file picker, selected-file preview (filename, extension badge, formatted file size), change/remove actions, client-side validation (`.pdf`/`.docx`/`.txt`, non-empty, 9 MB limit), and server-side extraction and validation.
- **Distraction-Free Quiz Attempt:** Unpaced question paper with sticky progress bar, live answered counter, collapsible question jump navigator (suitable for up to 30 questions), and an optional confirmation modal before submission. Correct answers and explanations are **never** sent to the attempt page. Unanswered questions are permitted.
- **Instant Grading & Detailed Results:** Displays score, percentage with SVG ring indicator, exact counts for Correct, Incorrect, Unanswered, and Total questions, filterable question-by-question review (`All`, `Correct`, `Incorrect`, `Unanswered`), option-level visual + text badges, and concise explanations.
- **Quiz History:** Chronological record (newest first) of completed attempts distinguishing `built_in` quizzes (`"Built-in quiz"`) from uploaded documents (`PDF`, `DOCX`, `TXT` + filename), along with completion timestamp, score, percentage, and native `<progress>` bar.

---

## Technology Stack

### Backend (from `requirements.txt`)
| Layer | Package / Tool | Version |
| --- | --- | --- |
| Web framework | `Flask` | `3.1.3` |
| Authentication | `Flask-Login` | `0.6.3` |
| Password hashing / WSGI utils | `Werkzeug` | `3.1.9` |
| ORM | `Flask-SQLAlchemy` / `SQLAlchemy` | `3.1.1` / `2.1.10` |
| Migrations | `Flask-Migrate` / `alembic` | `4.1.0` / `1.20.1` |
| Database driver | `PyMySQL` (MySQL, `utf8mb4`) | `1.2.4` |
| Form/validation packages | `Flask-WTF` / `WTForms` / `email-validator` | `1.3.0` / `3.3.2` / `2.4.0` |
| AI provider SDK | `groq` (`openai/gpt-oss-120b`) | `1.7.0` |
| PDF extraction | `pypdf` | `7.2.0` |
| DOCX extraction | `python-docx` / `lxml` | `1.2.0` / `6.2.1` |
| Environment loading | `python-dotenv` | `1.2.4` |
| Production WSGI server | `gunicorn` | `27.0.1` |
| Testing dependency | `pytest` | `9.2.0` |

### Frontend
- **Templating:** Server-rendered HTML via **Jinja2** (`3.1.6`)
- **UI Framework:** **Bootstrap 5.3.9** (via jsDelivr CDN with SRI hashes)
- **Custom Styles:** Scoped CSS design system in `app/static/css/style.css` (`dlv-*` classes and CSS custom properties)
- **Interactivity:** Zero-dependency vanilla JavaScript in `app/static/js/quiz.js` (progressive enhancement)
- **Typography:** Google Fonts — `Plus Jakarta Sans`, `Inter`, and `Instrument Serif` (with system font fallbacks)
- **Iconography:** Lightweight inline SVGs (no external icon library required)

---

## Project Architecture

```text
DELVE/
├── app/
│   ├── __init__.py              # Flask app factory (create_app), extensions & blueprints
│   ├── extensions.py            # SQLAlchemy (db), Migrate, LoginManager instances
│   ├── models.py                # User, QuizSession, QuizAttempt, Question models
│   ├── main/
│   │   ├── __init__.py
│   │   └── routes.py            # '/' (home) and '/dashboard'
│   ├── auth/
│   │   ├── __init__.py
│   │   └── routes.py            # '/auth/login', '/auth/register', '/auth/logout'
│   ├── quizzes/
│   │   ├── __init__.py
│   │   └── routes.py            # '/quizzes/create', '/document-upload', '/attempt/<id>', '/history'
│   ├── services/
│   │   ├── __init__.py
│   │   ├── ai_service.py        # Groq API integration, prompt, JSON schema & validation
│   │   ├── document_service.py  # PDF, DOCX, TXT extension check & text extraction
│   │   └── quiz_service.py      # Session creation, safe retrieval, grading, completion, history
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css        # Complete shared design system & responsive layout rules
│   │   └── js/
│   │       └── quiz.js          # Modular vanilla JS progressive enhancements
│   └── templates/
│       ├── base.html            # Shared navbar, flash region, footer, asset links
│       ├── main/
│       │   ├── home.html        # Public landing page
│       │   └── dashboard.html   # Authenticated learning workspace
│       ├── auth/
│       │   ├── login.html       # Login form
│       │   └── register.html    # Registration form
│       └── quizzes/
│           ├── create.html      # Built-in quiz configuration
│           ├── document_upload.html # Document upload & AI generation trigger
│           ├── attempt.html     # Active quiz attempt interface
│           ├── result.html      # Graded results & filterable answer review
│           ├── history.html     # Chronological completed quiz log
│           └── review.html      # Empty placeholder (no registered route)
├── migrations/
│   ├── alembic.ini
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
│       ├── 191c0b2e1469_create_users_table.py
│       ├── e22bab6e77dd_create_question_table.py
│       ├── e0fb8109d474_add_quiz_sessions_and_update_quiz_.py
│       ├── 4f2652efc4d1_create_quiz_attempts_table.py
│       └── 2cafd15baa50_allow_built_in_quiz_sessions.py
├── tests/
│   ├── __init__.py
│   ├── test_auth.py             # Empty placeholder
│   └── test_quizzes.py          # Empty placeholder
├── .env.example                 # Currently empty (see Environment Variables below)
├── config.py                    # Flask & MySQL configuration class
├── requirements.txt             # Pinned Python dependencies
└── run.py                       # Development entry point (debug=True)
```

---

## Route Reference

Blueprints are registered in `app/__init__.py` (`main` at `/`, `auth` at `/auth`, `quizzes` at `/quizzes`). Unauthenticated access to protected routes redirects to `auth.login`.

| Blueprint | Endpoint | URL | Methods | Auth | Template / Action |
| --- | --- | --- | --- | --- | --- |
| `main` | `main.home` | `/` | `GET` | Public | Renders `main/home.html` |
| `main` | `main.dashboard` | `/dashboard` | `GET` | Required | Renders `main/dashboard.html` |
| `auth` | `auth.login` | `/auth/login` | `GET`, `POST` | Public | Renders `auth/login.html`; validates `email`, `password`; redirects to `main.dashboard` on success |
| `auth` | `auth.register` | `/auth/register` | `GET`, `POST` | Public | Renders `auth/register.html`; validates `username`, `email`, `password`, `confirm_password`; flashes success & redirects to `auth.login` |
| `auth` | `auth.logout` | `/auth/logout` | `POST` | Required | Calls `logout_user()`, flashes success & redirects to `auth.login` |
| `quizzes` | `quizzes.create` | `/quizzes/create` | `GET`, `POST` | Required | Renders `quizzes/create.html`; validates `category` & `question_count`; creates `built_in` `QuizSession`; redirects to `quizzes.quiz_attempt` |
| `quizzes` | `quizzes.document_upload` | `/quizzes/document-upload` | `GET`, `POST` | Required | Renders `quizzes/document_upload.html`; accepts `multipart/form-data` (`document`, `question_count`); extracts text, generates quiz via Groq, saves `QuizSession`, redirects to `quizzes.quiz_attempt` (returns `400` on validation error, `502` on `QuizGenerationError`) |
| `quizzes` | `quizzes.quiz_attempt` | `/quizzes/attempt/<int:quiz_id>` | `GET`, `POST` | Required | `GET` renders `quizzes/attempt.html` with `questions` (correct answers & explanations stripped); `POST` grades `answer_1..answer_N`, completes session, creates `QuizAttempt`, renders `quizzes/result.html` (`404` if missing/unauthorized, `409` if already completed) |
| `quizzes` | `quizzes.history` | `/quizzes/history` | `GET` | Required | Renders `quizzes/history.html` ordered by `QuizAttempt.created_at DESC` |

### Key Form Contracts
- **Login (`POST /auth/login`):** `email`, `password`
- **Register (`POST /auth/register`):** `username`, `email`, `password`, `confirm_password`
- **Logout (`POST /auth/logout`):** POST form button (no fields)
- **Built-in Quiz (`POST /quizzes/create`):** `category`, `question_count`
- **Document Quiz (`POST /quizzes/document-upload`, `enctype="multipart/form-data"`):** `document`, `question_count`
- **Quiz Attempt (`POST /quizzes/attempt/<quiz_id>`):** `answer_1`, `answer_2`, ..., `answer_N` with values `A`, `B`, `C`, or `D` (omitted fields become `None`)

---

## Database Schema & Migrations

Configured in `config.py` using `mysql+pymysql://...` with `charset=utf8mb4` and `quote_plus` URL encoding for `DB_PASSWORD`.

### Tables (`app/models.py`)

#### `users` (`User`)
- `id` (`Integer`, PK)
- `username` (`String(255)`, NOT NULL, UNIQUE)
- `email` (`String(255)`, NOT NULL, UNIQUE)
- `password_hash` (`String(255)`, NOT NULL)
- Relationships: `quiz_attempts` (`1:N`), `quiz_sessions` (`1:N`)

#### `questions` (`Question`)
- `id` (`Integer`, PK)
- `category` (`String(64)`, NOT NULL)
- `question` (`Text`, NOT NULL)
- `options` (`JSON`, NOT NULL) — dict containing keys `A`, `B`, `C`, `D`
- `correct_option` (`String(1)`, NOT NULL)
- `explanation` (`Text`, NOT NULL)
- `question_hash` (`String(64)`, NOT NULL, UNIQUE)
- `is_active` (`Boolean`, NOT NULL, default `True`)
- `created_at` (`DateTime`, NOT NULL, default `datetime.utcnow`)

#### `quiz_sessions` (`QuizSession`)
- `id` (`Integer`, PK)
- `user_id` (`Integer`, FK → `users.id`, NOT NULL)
- `quiz_data` (`JSON`, NOT NULL) — `{"questions": [...]}`
- `user_answers` (`JSON`, NULL) — list aligned with question order (`"A".."D"` or `None`)
- `source_filename` (`String(255)`, NULL) — `None` for built-in quizzes; sanitized filename for document quizzes
- `source_type` (`String(10)`, NOT NULL) — `"built_in"`, `"PDF"`, `"DOCX"`, or `"TXT"`
- `question_count` (`Integer`, NOT NULL)
- `status` (`String(20)`, NOT NULL, default `"in_progress"`) — becomes `"completed"` on submit
- `created_at` (`DateTime`, NOT NULL, default `datetime.utcnow`)
- `completed_at` (`DateTime`, NULL)
- Relationship: `quiz_attempts` (`1:1`, `uselist=False`)

#### `quiz_attempts` (`QuizAttempt`)
- `id` (`Integer`, PK)
- `user_id` (`Integer`, FK → `users.id`, NOT NULL)
- `quiz_session_id` (`Integer`, FK → `quiz_sessions.id`, NULL, UNIQUE)
- `score` (`Integer`, NOT NULL)
- `total_questions` (`Integer`, NOT NULL)
- `created_at` (`DateTime`, NULL, default `datetime.utcnow`)

### Migration History (`migrations/versions/`)
1. `191c0b2e1469_create_users_table.py`
2. `e22bab6e77dd_create_question_table.py`
3. `e0fb8109d474_add_quiz_sessions_and_update_quiz_.py`
4. `4f2652efc4d1_create_quiz_attempts_table.py`
5. `2cafd15baa50_allow_built_in_quiz_sessions.py`

---

## Document Processing & AI Generation Pipeline

1. **Upload limit:** Flask enforces `MAX_CONTENT_LENGTH = 10 * 1024 * 1024` (10 MB) in `config.py`. The upload UI adds a client-side check at 9 MB (`maxFileSize = 9 * 1024 * 1024`) plus non-empty and extension checks before submission.
2. **Text Extraction (`app/services/document_service.py`):**
   - Checks extension against `{".pdf", ".docx", ".txt"}`.
   - **PDF:** Extracted via `pypdf.PdfReader`; rejects encrypted or corrupted PDFs (`PdfReadError`).
   - **DOCX:** Paragraph text extracted via `python-docx`; rejects corrupted archives (`BadZipFile`, `PackageNotFoundError`).
   - **TXT:** Decoded strictly using `utf-8-sig`; rejects unsupported encodings (`UnicodeDecodeError`).
   - Rejects documents yielding empty text.
3. **Quiz Generation (`app/services/ai_service.py`):**
   - Calls Groq Chat Completions with `model="openai/gpt-oss-120b"` and `max_completion_tokens=20000`.
   - Uses strict JSON schema structured output (`name: "delve_quiz"`, `strict: True`) enforcing exact `minItems`/`maxItems` equal to `question_count`.
   - Enforces a source-grounded prompt that treats uploaded text as content (not instructions) and forbids external unsupported facts.
   - Enforces a **difficulty distribution**:
     - `question_count // 5` questions with `difficulty_score` `9` or `10` (2, 4, or 6 questions for 10, 20, or 30).
     - Remaining questions with `difficulty_score` `7` or `8` (8, 16, or 24 questions for 10, 20, or 30).
   - Verifies response structure, non-empty strings, exact option keys (`A`–`D`), valid `correct_option`, non-empty `explanation`, and exact difficulty counts via `validate_quiz_data()`.
   - Raises `QuizGenerationError` on Groq rate limit, connection, API status, empty output, truncation (`finish_reason == "length"`), JSON decode, or validation failures.
4. **Safe Attempt & Grading (`app/services/quiz_service.py`):**
   - `get_attempt_questions()` returns copies containing **only** `question` and `options`.
   - `complete_quiz()` prevents duplicate submissions (`status != "in_progress"` returns `None` → HTTP `409`), grades answers against `correct_option`, stores `user_answers`, marks the session `"completed"`, sets `completed_at`, and persists a `QuizAttempt` inside a rollback-safe transaction.

---

## Frontend Design System & Accessibility

- **Visual Direction:** Light editorial SaaS aesthetic (`#F6F7FA` canvas, `#FFFFFF` elevated cards, `#0E1C2F` deep slate anchor panels, cobalt `#1D4ED8` primary accent, scientific teal `#0F766E` document/success accent).
- **Scoped Styling:** All custom tokens and component rules live in `app/static/css/style.css` under `dlv-*` selectors to avoid conflicting with Bootstrap defaults.
- **Zero-Dependency JavaScript:** `app/static/js/quiz.js` initializes page-scoped progressive enhancements on `DOMContentLoaded`:
  - `IntersectionObserver` scroll reveals (`[data-dlv-reveal]`)
  - Pointer-tracking card spotlight effect (`.dlv-spotlight`, fine pointers only)
  - Accessible password visibility toggles (`[data-dlv-toggle-password]`)
  - Live quiz configuration summary
  - Document drag-and-drop, preview, replacement, removal, validation, and submit loading state
  - Live attempt progress bar, answered counter, question navigator state, and submit confirmation modal
  - Client-side result review filters (`All`, `Correct`, `Incorrect`, `Unanswered`)
- **Accessibility & Reduced Motion:**
  - Skip-to-content link, semantic landmarks, `<fieldset>`/`<legend>` groups, visible `:focus-visible` outlines, keyboard-operable upload zone (`Enter`/`Space`), ARIA labels and live regions, and non-color-only status indicators (icons + text badges).
  - Full `@media (prefers-reduced-motion: reduce)` handling disables animations/transitions and keeps all content immediately visible.
  - Every core HTML form continues to work cleanly if JavaScript is unavailable.

---

## Environment Variables

Create a `.env` file in the project root before running the application (`.env.example` is currently empty). Required keys read by `config.py` and `app/services/ai_service.py`:

```env
# Flask
SECRET_KEY=your-secret-key-here

# MySQL Database
DB_HOST=127.0.0.1
DB_PORT=3306
DB_NAME=delve
DB_USER=your-db-user
DB_PASSWORD=your-db-password

# Groq AI (required for document-based quiz generation)
GROQ_API_KEY=your-groq-api-key
```

> **Note:** `app/services/ai_service.py` raises `ValueError("No valid API key present.")` at import time if `GROQ_API_KEY` is missing or empty.

---

## Local Setup & Running

### 1. Clone and activate the virtual environment

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure environment & database
1. Create `.env` using the variables listed in [Environment Variables](#environment-variables).
2. Ensure your MySQL server is running and the target database (`DB_NAME`, `utf8mb4`) exists.
3. Apply migrations:
   ```bash
   flask --app run.py db upgrade
   ```
4. Seed active records into the `questions` table if you want to use Mode A (Built-in Quizzes). No seeding script is currently included in the repository.

### 4. Start the development server
```bash
python run.py
```

By default, Flask serves DELVE at `http://127.0.0.1:5000/` with `debug=True`.

For production WSGI serving (included in `requirements.txt`):
```bash
gunicorn "run:app"
```

---

## Current Limitations & Known Notes

- **Pre-existing bug in `app/quizzes/routes.py` (`create`):** After checking `if questions is None: error = "Not enough questions available in this category."`, there is no `else:` branch, so `prepare_quiz_data(questions)` still executes if a category has fewer active questions than requested.
- **No category stored for built-in sessions:** `QuizSession` stores `source_type = "built_in"` and `source_filename = None`, so Quiz History displays `"Built-in quiz"` without a category label.
- **No historical result-detail route:** Past attempts in Quiz History display summary metadata only; there is no registered route to reopen an older attempt's question-by-question breakdown.
- **No quiz timer or mid-attempt answer persistence:** Quiz attempts are unpaced and submit all selected answers in a single POST request.
- **No account recovery, social login, or CSRF template tokens:** Login/register use raw HTML POST forms matching `app/auth/routes.py`; `Flask-WTF` is installed in `requirements.txt` but `CSRFProtect` is not enabled in `app/__init__.py`.
- **Empty placeholder files:** `app/templates/quizzes/review.html`, `tests/test_auth.py`, `tests/test_quizzes.py`, and `.env.example` are currently empty.
- **Upload error-handler UX:** If a request exceeds Flask's 10 MB `MAX_CONTENT_LENGTH`, Flask returns a default `413` response; the client-side check limits selection to 9 MB.
- **Document quiz latency:** Generating 20 or 30 schema-validated questions via Groq may take several seconds depending on document length and API response time.

---

*DELVE — From Curiosity to Clarity.*
