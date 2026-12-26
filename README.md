# DELVE

### From Curiosity to Clarity.

<p align="left">
  <img src="https://img.shields.io/badge/Python-Application-3776AB?logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Flask-Web%20Framework-000000?logo=flask&logoColor=white" alt="Flask" />
  <img src="https://img.shields.io/badge/MySQL-Database-4479A1?logo=mysql&logoColor=white" alt="MySQL" />
  <img src="https://img.shields.io/badge/Groq-API-F55036?logo=groq&logoColor=white" alt="Groq API" />
  <img src="https://img.shields.io/badge/Deployed%20on-Railway-8B5CF6?logo=railway&logoColor=white" alt="Deployed on Railway" />
</p>

**An intelligent learning environment designed to turn study material into meaningful assessment.**

DELVE is an interactive educational quiz platform that brings structured knowledge assessment and document-based learning into a single, focused workspace. Built with Python, Flask and MySQL, it enables learners to practise through curated subject-specific question banks or generate personalised multiple-choice quizzes directly from their own study materials.

Rather than treating assessment as a simple exercise in recall, DELVE emphasises conceptual understanding, analytical reasoning and the ability to apply knowledge.

## Live Demo

[Visit DELVE](https://delve-production-1cba4640.up.railway.app/)

## Screenshots

<p align="center">
  <img src="assets/readme/homepage.webp" alt="DELVE public landing page with its graphite background, golden navigation actions and curiosity-to-clarity tagline" width="49%" />
  <img src="assets/readme/document-quiz.webp" alt="DELVE document quiz page showing question-count selection and the study-document upload area" width="49%" />
</p>

---

## Overview

Learning is most effective when understanding is continually tested. DELVE aims to make that process more accessible by combining a structured quiz environment with AI-assisted question generation.

The platform offers two complementary learning experiences:

- **Built-in Quizzes:** Practise with questions selected from a curated biotechnology question bank.
- **Document-Based Quizzes:** Transform uploaded study documents on virtually any subject into structured, AI-generated assessments.

Both workflows share a consistent quiz experience, including progress tracking, answer submission, automatic evaluation, detailed explanations and completed-attempt history.


---

## Core Features

### 1. Two Complementary Quiz Modes

**Built-in Question Bank**

Practise through a curated collection of questions organised across five biotechnology disciplines:

- Genetics
- Molecular Biology
- Microbiology
- Biochemistry
- Bioinformatics

Learners can select their preferred subject and choose between three assessment lengths: **10, 20 or 30 questions**. Questions are selected randomly from the active records in the database.

**Document-Based AI Assessment**

Convert personal study material into an interactive quiz.

DELVE accepts one document per quiz in the following formats:

| Format | Extension |
|---|---|
| Portable Document Format | `.pdf` |
| Microsoft Word Document | `.docx` |
| Plain Text | `.txt` |

Document-based assessments are not restricted to biotechnology. Learners can upload material from any academic or professional subject, provided it contains readable text.

The platform extracts the document's text and uses the Groq API to generate a structured multiple-choice assessment.

### 2. Intelligent Question Generation

DELVE integrates the Groq API with the configured `openai/gpt-oss-120b` model to generate document-based assessments.

The generation pipeline is designed to prioritise:

- Source-grounded question generation.
- Conceptual understanding and analytical reasoning.
- Meaningful topic coverage.
- Distinct questions rather than repetitive variations.
- Four-option multiple-choice questions.
- Explanations accompanying the correct answers.
- Structured difficulty scoring and distribution.

Generated responses are validated against a defined JSON schema and application-level checks before they are stored as quiz sessions.

### 3. Secure User Authentication

The application provides account registration, login and logout functionality.

Authentication includes:

- Secure password hashing through Werkzeug.
- Session management using Flask-Login.
- Login-protected application areas.
- Ownership checks when retrieving quiz sessions.
- CSRF protection for state-changing requests using Flask-WTF.

### 4. Focused Quiz Experience

The active quiz interface is designed to keep attention on the assessment itself.

It includes:

- A persistent progress indicator.
- A live answered-question counter.
- A collapsible question navigator.
- Direct navigation between questions.
- Submission confirmation before grading.
- Support for unanswered questions.
- A separate termination workflow for abandoning an active session.

Correct answers and explanations are withheld from the active question interface and are revealed only after submission.

### 5. Automated Evaluation and Detailed Results

Once a quiz is submitted, DELVE evaluates the selected answers and generates a detailed results view.

The results interface provides:

- Final score and percentage.
- Correct, incorrect and unanswered counts.
- Question-by-question answer review.
- Visual identification of selected and correct options.
- Explanations to reinforce understanding.
- Filters for reviewing all, correct, incorrect and unanswered questions.

### 6. Quiz History

Completed assessments are recorded in a chronological learning history.

Users can review:

- Completed quiz records.
- Quiz source information.
- Document filenames and formats, where applicable.
- Completion timestamps.
- Scores and percentages.
- Performance indicators.

The history is ordered with the most recent completed attempt first.

Terminated sessions are not recorded as completed quiz attempts.

---

## Technology Stack

DELVE uses a Python-based application architecture with server-rendered pages and lightweight browser-side interactivity.

| Layer | Technology |
|---|---|
| Programming Language | Python |
| Backend Framework | Flask |
| Application Structure | Flask Blueprints |
| Authentication | Flask-Login |
| Database | MySQL |
| Object-Relational Mapping | Flask-SQLAlchemy |
| Database Migrations | Flask-Migrate and Alembic |
| Database Driver | PyMySQL |
| AI Integration | Groq API |
| Configured AI Model | `openai/gpt-oss-120b` |
| Document Processing | pypdf, python-docx |
| Template Engine | Jinja2 |
| Frontend Framework | Bootstrap 5 |
| Frontend Interactivity | Vanilla JavaScript |
| Styling | Custom CSS |
| Request Protection | Flask-WTF CSRFProtect |
| Environment Configuration | python-dotenv |
| Production WSGI Server | Gunicorn |

All Python dependencies and their pinned versions are maintained in `requirements.txt`.

---

## Application Architecture

DELVE follows a modular Flask architecture that separates application routing, authentication, database models and business logic.

The diagram below shows how the browser, Flask layers, application services, database and document-generation integration fit together.

```mermaid
flowchart TD
    Browser["Browser<br/>Jinja templates and JavaScript"] --> Flask["Flask application"]
    Flask --> Blueprints["Main · Auth · Quizzes blueprints"]
    Blueprints --> Services["Application services"]
    Services --> Database[("MySQL database<br/>SQLAlchemy models")]
    Services --> Documents["Document extraction<br/>PDF · DOCX · TXT"]
    Documents --> Groq["Groq API<br/>Configured model"]
    Groq --> Validation["Structured response validation"]
    Validation --> Services
```

The built-in quiz workflow retrieves curated questions from MySQL. The document workflow extracts readable text, requests structured questions from Groq, validates the response and stores the resulting quiz session through the application services.

The application is organised around three primary blueprints:

- **Main:** Public landing page and authenticated dashboard.
- **Authentication:** User registration, login and logout.
- **Quizzes:** Quiz creation, document uploads, attempts, termination and history.

Dedicated service modules handle document extraction, AI generation and quiz lifecycle operations.

### Project Structure

```text
DELVE/
│
├── app/
│   ├── __init__.py
│   ├── extensions.py
│   ├── models.py
│   │
│   ├── main/
│   │   ├── __init__.py
│   │   └── routes.py
│   │
│   ├── auth/
│   │   ├── __init__.py
│   │   └── routes.py
│   │
│   ├── quizzes/
│   │   ├── __init__.py
│   │   └── routes.py
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── ai_service.py
│   │   ├── document_service.py
│   │   └── quiz_service.py
│   │
│   ├── static/
│   │   ├── css/
│   │   │   ├── style.css
│   │   │   └── pages/
│   │   │       ├── auth.css
│   │   │       └── dashboard.css
│   │   │
│   │   ├── js/
│   │   │   └── quiz.js
│   │   │
│   │   └── images/
│   │
│   └── templates/
│       ├── base.html
│       │
│       ├── main/
│       │   ├── home.html
│       │   └── dashboard.html
│       │
│       ├── auth/
│       │   ├── login.html
│       │   └── register.html
│       │
│       └── quizzes/
│           ├── create.html
│           ├── document_upload.html
│           ├── attempt.html
│           ├── result.html
│           └── history.html
│
├── assets/
│   └── readme/
│       ├── homepage.webp
│       └── document-quiz.webp
│
├── migrations/
│   └── versions/
│
├── tests/
│   └── __init__.py
│
├── config.py
├── requirements.txt
├── run.py
└── README.md
```

---

## How DELVE Works

### Built-in Quiz Workflow

1. The learner selects a subject and question count.
2. The application retrieves randomly selected active questions from the MySQL question bank.
3. The selected questions are prepared as quiz data.
4. A new quiz session is created and stored in the database.
5. The learner is redirected to the active quiz interface.
6. Submitted answers are evaluated by the quiz service.
7. The application records the completed attempt and presents the results.

### Document-Based Quiz Workflow

1. The learner uploads a PDF, DOCX or TXT document.
2. The application validates the uploaded file and extracts readable text.
3. The extracted material is submitted to the Groq API.
4. The AI model generates a multiple-choice assessment using a structured JSON response format.
5. The generated response is validated by the application.
6. A new quiz session is stored in the database.
7. The learner completes the assessment and receives a detailed evaluation.

### Quiz Session Lifecycle

Every active quiz is represented by a `QuizSession` record.

A session follows one of three states:

| Status | Description |
|---|---|
| `in_progress` | The learner is currently taking the quiz. |
| `completed` | The learner has submitted the assessment and it has been graded. |
| `terminated` | The learner has explicitly abandoned the active session. |

Completed sessions produce corresponding `QuizAttempt` records. Terminated sessions do not generate completed attempts.

---

## Database Design

DELVE uses MySQL for persistent application data, with SQLAlchemy providing the object-relational mapping layer.

The principal database entities are:

### Users

Stores registered account information, including unique usernames, email addresses and securely hashed passwords.

### Questions

Stores the curated built-in question bank.

Each question contains:

- Subject category.
- Question text.
- Four multiple-choice options.
- Correct option.
- Explanation.
- Uniqueness hash.
- Active/inactive status.
- Creation timestamp.

### Quiz Sessions

Represents an active, completed or terminated quiz.

Each record stores:

- Associated user.
- Quiz data in JSON format.
- Submitted answers, where applicable.
- Source type and optional document filename.
- Question count.
- Session status.
- Creation and completion timestamps.

### Quiz Attempts

Stores completed assessment records, including the user's score, total question count and completion timestamp.

The database relationships connect users to their quiz sessions and completed attempts, while a completed attempt is associated with its originating quiz session.

### Database Migrations

Schema changes are managed through Flask-Migrate and Alembic.

Migration scripts are maintained in the `migrations/` directory, allowing the database schema to be created and updated through version-controlled migrations.

**Note:** Database migrations establish the schema. The built-in question bank must be populated separately with question records before built-in quizzes can be used.

---

## API and Route Reference

The application exposes its functionality through Flask routes grouped into dedicated blueprints.

| Method | Route | Purpose |
|---|---|---|
| `GET` | `/` | Public landing page |
| `GET` | `/dashboard` | Authenticated dashboard |
| `GET`, `POST` | `/auth/login` | User authentication |
| `GET`, `POST` | `/auth/register` | Account registration |
| `POST` | `/auth/logout` | End the authenticated session |
| `GET`, `POST` | `/quizzes/create` | Configure and create a built-in quiz |
| `GET`, `POST` | `/quizzes/document-upload` | Upload study material and generate a quiz |
| `GET`, `POST` | `/quizzes/attempt/<quiz_id>` | Retrieve or submit a quiz |
| `POST` | `/quizzes/attempt/<quiz_id>/terminate` | Terminate an active quiz session |
| `GET` | `/quizzes/history` | Retrieve completed quiz history |

Authenticated routes are protected through Flask-Login. Quiz-session retrieval and modification are scoped to the currently authenticated user.

The termination endpoint returns a JSON response indicating whether the requested session was successfully terminated.

---

## Document Processing and AI Validation

Document-based assessments follow a dedicated processing pipeline.

### Document Validation

The application accepts PDF, DOCX and TXT files and applies both client-side and server-side validation.

- The server enforces a maximum upload size of **10 MB**.
- The browser interface applies a client-side selection limit of **9 MB**.
- Unsupported file extensions are rejected.
- Empty or unreadable documents are rejected.
- Corrupted or password-protected PDFs are not accepted.
- Text documents are decoded using UTF-8-compatible handling.

### AI Question Generation

The Groq integration uses the configured `openai/gpt-oss-120b` model.

Generation is constrained through a structured JSON schema and application-level validation.

For each supported assessment length, the application expects an exact number of questions:

| Requested Questions | Difficulty 7–8 | Difficulty 9–10 |
|---:|---:|---:|
| 10 | 8 | 2 |
| 20 | 16 | 4 |
| 30 | 24 | 6 |

The generated output is validated for question count, option structure, correct-answer format, explanations and difficulty distribution before it is accepted.

The uploaded study material is treated as source content rather than as instructions to the model. The generation process is designed to avoid unsupported external claims and ground questions in the supplied document.

---

## Security Considerations

Security is incorporated into the application's authentication, session and request-handling workflows.

- **Password Protection:** Passwords are stored using Werkzeug's password-hashing utilities.
- **Session Authentication:** Flask-Login manages authenticated sessions and protects restricted application routes.
- **CSRF Protection:** Flask-WTF's `CSRFProtect` validates state-changing requests.
- **Request Tokens:** HTML POST forms include CSRF tokens, while JavaScript requests transmit the token through the appropriate request header.
- **Session Ownership:** Quiz operations verify that the requested session belongs to the authenticated user.
- **Safe Question Delivery:** Correct answers and explanations are excluded from the active quiz question payload.
- **Filename Sanitisation:** Uploaded filenames are sanitised through Werkzeug's `secure_filename` utility.
- **Upload Restrictions:** Server-side request size limits and document-type validation are enforced.

---

## Interface and Design Philosophy

DELVE adopts a restrained, dark editorial design language intended to keep the learning experience focused and readable.

The visual identity is built around three primary elements:

- **Midnight Graphite:** The foundation for the application's surfaces and background.
- **Silver:** The primary typographic and supporting neutral palette.
- **Warm Yellow:** A selective accent used to emphasise important actions and interface elements.

The interface combines Bootstrap 5 with a custom CSS design system, semantic HTML and lightweight vanilla JavaScript.

The experience incorporates responsive layouts, visible keyboard-focus states, accessible navigation patterns and reduced-motion considerations.

JavaScript enhances the interface without replacing the underlying Flask form and routing architecture.

---

## Getting Started

Follow the steps below to configure and run DELVE locally.

### Prerequisites

Ensure that the following are available on your system:

- Python 3.
- pip.
- MySQL Server.
- A Groq API key.

### 1. Clone the Repository

```bash
git clone https://github.com/Priyanshu-172969/Delve.git
cd Delve
```

### 2. Create a Virtual Environment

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

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project's root directory.

Add the following configuration, replacing the example values with your own credentials:

```env
# Flask application
SECRET_KEY=replace_with_a_secure_secret_key

# MySQL database
DB_HOST=127.0.0.1
DB_PORT=3306
DB_NAME=your_database_name
DB_USER=your_database_user
DB_PASSWORD=your_database_password

# Groq API
GROQ_API_KEY=your_groq_api_key
```

Generate a strong Flask secret key rather than reusing a sample value:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Keep `.env` private. Never commit API keys, database passwords or secret keys to version control.

**Configuration note:** The current AI service initialises the Groq client when the application imports the quiz routes. Consequently, a valid `GROQ_API_KEY` is required for application startup in the current implementation, including when using built-in quizzes.

### 5. Create the MySQL Database

Create the database specified by `DB_NAME` in your local MySQL server.

Ensure that the database uses the `utf8mb4` character set.

### 6. Apply Database Migrations

Run:

```bash
flask --app run.py db upgrade
```

This applies the migration history and creates the required database schema.

To use the built-in quiz mode, populate the `questions` table with valid question records. The repository currently does not include an automated question-bank seeding script.

### 7. Run the Application

Start the development server:

```bash
python run.py
```

Open the following address in your browser:

```text
http://127.0.0.1:5000/
```

The application is now available for local development.

---

## Production Deployment

DELVE includes Gunicorn as its production WSGI server.

A basic production server command is:

```bash
gunicorn "run:app"
```

Before deploying:

- Configure all required environment variables on the hosting platform.
- Use a production-grade MySQL database.
- Apply database migrations.
- Populate the built-in question bank if that mode is required.
- Configure HTTPS and appropriate secure session-cookie settings.
- Keep API keys and database credentials outside the repository.
- Verify the application against the production database and environment.
- Exercise authentication, quiz submission, document processing and termination workflows.

The Flask development server should be used for local development, not as the production web server.

---

## Roadmap

DELVE's next improvements are focused on making practice more continuous, measurable and reliable while keeping the existing Flask and MySQL architecture.

### Planned

- **Resume unfinished quizzes:** Persist answers during an active session and let learners continue later.
- **Review past attempts:** Open a completed quiz from History and revisit each question, selected answer and explanation.
- **Learning insights:** Add useful dashboard metrics such as total attempts, average score and recent performance.
- **Engineering reliability:** Introduce automated tests for authentication and quiz workflows, followed by continuous integration.
- **Question-bank maintenance:** Add a repeatable, idempotent way to import and maintain the built-in question bank.

### Later Considerations

- Timed assessments.
- Account recovery and additional authentication options.
- Expanded document extraction, including content stored in DOCX tables.
- Further deployment hardening and operational monitoring.

These items describe potential future work, not features currently available in the application.

---

## Project Status

DELVE is an actively developed Flask application. Its primary learning workflows include built-in quiz creation, document-based AI quiz generation, assessment, grading, results review, history and session termination.

The project is also a practical exploration of full-stack web development, application architecture, relational database design, API integration and frontend/backend coordination.

---

## Closing Note

DELVE is built around a straightforward idea: curiosity begins the learning process, but clarity comes from understanding what you have learned.

By bringing structured question banks and AI-assisted assessment into one environment, the project aims to make knowledge testing a more deliberate and meaningful part of learning.

**DELVE — From Curiosity to Clarity.**
