
import pytest
from io import BytesIO
from types import SimpleNamespace

from app.extensions import db
from app.models import User, QuizSession, QuizAttempt

import app.quizzes.routes as quiz_routes


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def create_test_user(username="testuser", email="test@example.com"):

    user = User(
        username=username,
        email=email
    )

    user.set_password("StrongPass123!")

    db.session.add(user)
    db.session.commit()

    return user


def login_test_user(client, user):

    response = client.post(
        "/auth/login",
        data={
            "email": user.email,
            "password": "StrongPass123!"
        }
    )

    assert response.status_code == 302


def create_test_quiz_data():

    questions = []

    for i in range(10):

        questions.append({
            "question": f"Test question {i + 1}",
            "options": {
                "A": "Option A",
                "B": "Option B",
                "C": "Option C",
                "D": "Option D"
            },
            "correct_option": "A",
            "explanation": "Option A is correct."
        })

    return {"questions": questions}


def create_test_session(user):

    return quiz_routes.create_quiz_session(
        user.id,
        create_test_quiz_data(),
        None,
        "built_in",
        10
    )


def create_test_questions():

    questions = []

    for i in range(10):

        question = SimpleNamespace(
            question=f"Test question {i + 1}",
            options={
                "A": "Option A",
                "B": "Option B",
                "C": "Option C",
                "D": "Option D"
            },
            correct_option="A",
            explanation="Option A is correct."
        )

        questions.append(question)

    return questions


# ============================================================
# 1. CREATE QUIZ ROUTE
# ============================================================

def test_create_quiz_requires_login(client):

    response = client.get("/quizzes/create")

    assert response.status_code == 302
    assert "/auth/login" in response.location


def test_create_quiz_page_loads(client):

    user = create_test_user()
    login_test_user(client, user)

    response = client.get("/quizzes/create")

    assert response.status_code == 200


def test_create_quiz_rejects_invalid_category(client):

    user = create_test_user()
    login_test_user(client, user)

    response = client.post(
        "/quizzes/create",
        data={
            "category": "Invalid Category",
            "question_count": "10"
        }
    )

    assert response.status_code == 200
    assert b"Please Select a valid category" in response.data


def test_create_quiz_rejects_invalid_question_count(client):

    user = create_test_user()
    login_test_user(client, user)

    response = client.post(
        "/quizzes/create",
        data={
            "category": "Genetics",
            "question_count": "15"
        }
    )

    assert response.status_code == 200
    assert b"Please Select a valid question count" in response.data


def test_create_quiz_handles_insufficient_questions(client, monkeypatch):

    user = create_test_user()
    login_test_user(client, user)

    monkeypatch.setattr(
        quiz_routes,
        "get_questions_by_category",
        lambda category, count: None
    )

    response = client.post(
        "/quizzes/create",
        data={
            "category": "Genetics",
            "question_count": "10"
        }
    )

    assert response.status_code == 200
    assert b"Not enough questions available" in response.data


def test_create_quiz_successfully_creates_session(client, monkeypatch):

    user = create_test_user()
    login_test_user(client, user)

    questions = create_test_questions()

    monkeypatch.setattr(
        quiz_routes,
        "get_questions_by_category",
        lambda category, count: questions
    )

    response = client.post(
        "/quizzes/create",
        data={
            "category": "Genetics",
            "question_count": "10"
        }
    )

    assert response.status_code == 302
    assert "/quizzes/attempt/" in response.location

    saved_session = QuizSession.query.filter_by(
        user_id=user.id
    ).first()

    assert saved_session is not None
    assert saved_session.source_type == "built_in"
    assert saved_session.question_count == 10
    assert saved_session.status == "in_progress"


# ============================================================
# 2. QUIZ HISTORY ROUTE
# ============================================================

def test_quiz_history_requires_login(client):

    response = client.get("/quizzes/history")

    assert response.status_code == 302
    assert "/auth/login" in response.location


def test_quiz_history_page_loads(client):

    user = create_test_user()
    login_test_user(client, user)

    response = client.get("/quizzes/history")

    assert response.status_code == 200
    assert b"Quiz History" in response.data


def test_quiz_history_displays_only_current_user_attempts(client):

    user = create_test_user()

    another_user = create_test_user(
        "anotheruser",
        "another@example.com"
    )

    login_test_user(client, user)

    owner_attempt = QuizAttempt(
        user_id=user.id,
        quiz_session_id=None,
        score=8,
        total_questions=10
    )

    another_attempt = QuizAttempt(
        user_id=another_user.id,
        quiz_session_id=None,
        score=3,
        total_questions=10
    )

    db.session.add_all([
        owner_attempt,
        another_attempt
    ])

    db.session.commit()

    response = client.get("/quizzes/history")

    assert response.status_code == 200

    assert b"8/10" in response.data
    assert b"3/10" not in response.data


# ============================================================
# 3. DOCUMENT UPLOAD ROUTE
# ============================================================

def test_document_upload_page_loads(client):

    user = create_test_user()
    login_test_user(client, user)

    response = client.get("/quizzes/document-upload")

    assert response.status_code == 200


def test_document_upload_rejects_invalid_question_count(client):

    user = create_test_user()
    login_test_user(client, user)

    response = client.post(
        "/quizzes/document-upload",
        data={
            "question_count": "15"
        }
    )

    assert response.status_code == 400
    assert b"Please select valid question number" in response.data


def test_document_upload_rejects_missing_document(client):

    user = create_test_user()
    login_test_user(client, user)

    response = client.post(
        "/quizzes/document-upload",
        data={
            "question_count": "10"
        }
    )

    assert response.status_code == 400
    assert b"Please select a document" in response.data


def test_document_upload_handles_extraction_error(client, monkeypatch):

    user = create_test_user()
    login_test_user(client, user)

    monkeypatch.setattr(
        quiz_routes,
        "extract_document_text",
        lambda uploaded_file: (_ for _ in ()).throw(
            ValueError("Invalid document")
        )
    )

    response = client.post(
        "/quizzes/document-upload",
        data={
            "question_count": "10",
            "document": (
                BytesIO(b"Some text"),
                "notes.txt"
            )
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 400
    assert b"Invalid document" in response.data


def test_document_upload_handles_ai_generation_error(client, monkeypatch):

    user = create_test_user()
    login_test_user(client, user)

    monkeypatch.setattr(
        quiz_routes,
        "extract_document_text",
        lambda uploaded_file: "Some study material."
    )

    def raise_generation_error(source_text, question_count):
        raise quiz_routes.QuizGenerationError("AI service unavailable")

    monkeypatch.setattr(
        quiz_routes,
        "generate_quiz",
        raise_generation_error
    )

    response = client.post(
        "/quizzes/document-upload",
        data={
            "question_count": "10",
            "document": (
                BytesIO(b"Some text"),
                "notes.txt"
            )
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 502
    assert b"AI service unavailable" in response.data


def test_document_upload_successfully_creates_quiz(client, monkeypatch):

    user = create_test_user()
    login_test_user(client, user)

    quiz_data = create_test_quiz_data()

    monkeypatch.setattr(
        quiz_routes,
        "extract_document_text",
        lambda uploaded_file: "Some study material."
    )

    monkeypatch.setattr(
        quiz_routes,
        "generate_quiz",
        lambda source_text, count: quiz_data
    )

    response = client.post(
        "/quizzes/document-upload",
        data={
            "question_count": "10",
            "document": (
                BytesIO(b"Some text"),
                "notes.txt"
            )
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 302
    assert "/quizzes/attempt/" in response.location

    saved_session = QuizSession.query.filter_by(
        user_id=user.id
    ).first()

    assert saved_session is not None
    assert saved_session.source_filename == "notes.txt"
    assert saved_session.source_type == "TXT"
    assert saved_session.question_count == 10


# ============================================================
# 4. QUIZ ATTEMPT ROUTE
# ============================================================

def test_quiz_attempt_requires_login(client):

    response = client.get("/quizzes/attempt/1")

    assert response.status_code == 302
    assert "/auth/login" in response.location


def test_quiz_attempt_page_loads(client):

    user = create_test_user()
    login_test_user(client, user)

    session = create_test_session(user)

    response = client.get(
        f"/quizzes/attempt/{session.id}"
    )

    assert response.status_code == 200
    assert b"Test question 1" in response.data
    assert b"Option A" in response.data


def test_quiz_attempt_rejects_nonexistent_session(client):

    user = create_test_user()
    login_test_user(client, user)

    response = client.get("/quizzes/attempt/9999")

    assert response.status_code == 404


def test_quiz_attempt_successfully_submits_answers(client):

    user = create_test_user()
    login_test_user(client, user)

    session = create_test_session(user)

    user_answers = {
        f"answer_{i}": "A"
        for i in range(1, 11)
    }

    response = client.post(
        f"/quizzes/attempt/{session.id}",
        data=user_answers
    )

    db.session.refresh(session)

    assert response.status_code == 200
    assert b"Your answers are ready for review" in response.data

    assert session.status == "completed"
    assert session.user_answers == ["A"] * 10

    assert QuizAttempt.query.filter_by(
        quiz_session_id=session.id
    ).count() == 1


def test_quiz_attempt_rejects_failed_submission(client, monkeypatch):

    user = create_test_user()
    login_test_user(client, user)

    session = create_test_session(user)

    monkeypatch.setattr(
        quiz_routes,
        "complete_quiz",
        lambda quiz_id, user_id, answers: None
    )

    response = client.post(
        f"/quizzes/attempt/{session.id}",
        data={
            f"answer_{i}": "A"
            for i in range(1, 11)
        }
    )

    assert response.status_code == 409


def test_quiz_attempt_rejects_terminated_session(client):

    user = create_test_user()
    login_test_user(client, user)

    session = create_test_session(user)

    session.status = "terminated"
    db.session.commit()

    response = client.get(
        f"/quizzes/attempt/{session.id}"
    )

    assert response.status_code == 404


# ============================================================
# 5. TERMINATE QUIZ ROUTE
# ============================================================

def test_terminate_quiz_successfully(client):

    user = create_test_user()
    login_test_user(client, user)

    session = create_test_session(user)

    response = client.post(
        f"/quizzes/attempt/{session.id}/terminate"
    )

    db.session.refresh(session)

    assert response.status_code == 200

    assert response.get_json()["success"] is True
    assert session.status == "terminated"


def test_terminate_quiz_rejects_nonexistent_session(client):

    user = create_test_user()
    login_test_user(client, user)

    response = client.post(
        "/quizzes/attempt/9999/terminate"
    )

    assert response.status_code == 404
    assert response.get_json()["success"] is False


def test_terminate_quiz_rejects_another_users_session(client):

    owner = create_test_user()

    another_user = create_test_user(
        "anotheruser",
        "another@example.com"
    )

    session = create_test_session(owner)

    login_test_user(client, another_user)

    response = client.post(
        f"/quizzes/attempt/{session.id}/terminate"
    )

    db.session.refresh(session)

    assert response.status_code == 404
    assert response.get_json()["success"] is False

    assert session.status == "in_progress"
