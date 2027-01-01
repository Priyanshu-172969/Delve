from datetime import datetime, timedelta, timezone
from app.services.quiz_service import (
    grade_quiz,
    create_quiz_session,
    get_quiz_session_for_user,
    get_attempt_questions,
    complete_quiz,
    terminate_quiz_session,
    save_quiz_answers,
    get_user_quiz_history,
    get_questions_by_category,
    prepare_quiz_data
)
from app.services.document_service import is_allowed_document
import pytest
from app.extensions import db
from app.models import User, QuizSession, QuizAttempt, Question






def test_grade_quiz_counts_correct_and_unanswered_answers():

    quiz_data = {
        "questions" : [
           {"correct_option" : "A"},
           {"correct_option" : "B"},
           {"correct_option" : "C"}
        ]
    }

    user_answers = ["A", "C", None]

    score = grade_quiz(quiz_data, user_answers)

    assert score == 1



def test_grade_quiz_rejects_mismatched_answer_count():

    quiz_data = {
        "questions": [
            {"correct_option": "A"},
            {"correct_option": "B"},
            {"correct_option": "C"}
        ]
    }

    user_answers = ["A", "B"]

    with pytest.raises(ValueError):
        grade_quiz(quiz_data, user_answers)



def test_invalid_options_as_answers():

    quiz_data = {
        "questions" : [
           { "correct_option" : "A"}
        ]
    }

    user_answers = ["E"]
    with pytest.raises(ValueError, match = "Invalid Response"):
        grade_quiz(quiz_data, user_answers)



def test_grade_quiz_rejects_non_list_answers():

    quiz_data = {
        "questions": [
            {"correct_option": "A"},
            {"correct_option": "B"}
        ]
    }

    user_answers = "AB"

    with pytest.raises(ValueError, match="Answers must be provided in form of a list"):
        grade_quiz(quiz_data, user_answers)


def test_all_correct_answer_score():

    quiz_data = {
        "questions" : [
           {"correct_option" : "A"},
           {"correct_option" : "B"},
           {"correct_option" : "C"}
        ]
    }

    user_answers = ["A", "B", "C"]

    score = grade_quiz(quiz_data, user_answers)

    assert score == 3



def test_all_wrong_answer_score():
    quiz_data = {
        "questions" : [
           {"correct_option" : "A"},
           {"correct_option" : "B"},
           {"correct_option" : "C"}
        ]
    }

    user_answers = ["C", "D", "A"]

    score = grade_quiz(quiz_data, user_answers)
    assert score == 0












def test_create_quiz_session_saves_session():

    user = User(username = "name" , email = "mail@example.com")
    user.set_password("StrongPassword123!")

    db.session.add(user)
    db.session.commit()

    quiz_data = {
        "questions" : [
            {"question" : "What is DNA"}
        ]
    }
    session = create_quiz_session(user.id , quiz_data , None, "built_in", 10)
    saved_session = db.session.get(QuizSession, session.id)

    assert saved_session is not None
    assert saved_session.user_id == user.id
    assert saved_session.quiz_data == quiz_data
    assert saved_session.source_filename == None
    assert saved_session.source_type == "built_in"
    assert saved_session.question_count == 10
    assert saved_session.status == "in_progress"


def test_get_quiz_session_for_correct_user():

    user = User(username="owner", email="owner@example.com")
    user.set_password("StrongPass123!")

    db.session.add(user)
    db.session.commit()

    quiz_data = {
        "questions": [
            {"question": "What is DNA?"}
        ]
    }

    session = create_quiz_session(
        user.id, quiz_data, None, "built_in", 10
    )

    retrieved_session = get_quiz_session_for_user(
        session.id, user.id
    )

    assert retrieved_session is not None
    assert retrieved_session.id == session.id
    assert retrieved_session.user_id == user.id


def test_get_quiz_session_for_wrong_user():

    owner = User(username="owner", email="owner@example.com")
    owner.set_password("StrongPass123!")

    another_user = User(username="anotheruser", email="another@example.com")
    another_user.set_password("StrongPass123!")

    db.session.add_all([owner, another_user])
    db.session.commit()

    quiz_data = {
        "questions": [
            {"question": "What is DNA?"}
        ]
    }

    session = create_quiz_session(
        owner.id, quiz_data, None, "built_in", 10
    )

    retrieved_session = get_quiz_session_for_user(
        session.id, another_user.id
    )

    assert retrieved_session is None    



def test_get_attempt_questions_hides_correct_answers():

    user = User(username = "name" , email = "mail@example.com")
    user.set_password("StrongPassword123!")

    db.session.add(user)
    db.session.commit()

    quiz_data = {
        "questions" : [
            {
                "question" : "Which of the following Nitrogeous base is missing in DNA?",
                "options" : { 
                    "A" : "Adenine",
                    "B" : "Uracil",
                    "C" : "Thymine",
                    "D" : "Cytosine"
                    },
                "correct_option" : "B",
                "explanation" : "Uracil is an integral part of RNA and it is absent in DNA"
            }
        ]
    }

    session = create_quiz_session(user.id, quiz_data, None, "built_in", 10)
    question = get_attempt_questions(session.id, user.id)

    assert question is not None
    assert len(question) == 1
    assert "question" in question[0]
    assert "options" in  question[0]
    assert "correct_option" not in question[0]
    assert "explanation" not in question[0]



def test_get_attempt_questions_restrict_another_user():

    user = User(username = "name" , email = "mail@example.com")
    user.set_password("StrongPassword123!")

    another_user = User(username = "another", email = "another@example.com")
    another_user.set_password("StrongerPass321!")

    db.session.add_all([user, another_user])
    db.session.commit()

    quiz_data = {
        "questions" : [
            {
                "question" : "Which of the following Nitrogeous base is missing in DNA?",
                "options" : { 
                    "A" : "Adenine",
                    "B" : "Uracil",
                    "C" : "Thymine",
                    "D" : "Cytosine"
                    },
                "correct_option" : "B",
                "explanation" : "Uracil is an integral part of RNA and it is absent in DNA"
            }
        ]
    }

    session = create_quiz_session(user.id, quiz_data, None, "built_in", 10)
    question = get_attempt_questions(session.id, another_user.id)

    assert question is None



@pytest.mark.parametrize("status", ["completed", "terminated"])
def test_get_attempt_questions_prevent_repeated_answer_submission(status):

    user = User(username = "name" , email = "mail@example.com")
    user.set_password("StrongPassword123!")

    db.session.add(user)
    db.session.commit()

    quiz_data = {
        "questions" : [
            {
                "question" : "Which of the following Nitrogeous base is missing in DNA?",
                "options" : { 
                    "A" : "Adenine",
                    "B" : "Uracil",
                    "C" : "Thymine",
                    "D" : "Cytosine"
                    },
                "correct_option" : "B",
                "explanation" : "Uracil is an integral part of RNA and it is absent in DNA"
            }
        ]
    }

    session = create_quiz_session(user.id, quiz_data, None, "built_in", 10)

    session.status = status
    db.session.commit()

    question = get_attempt_questions(session.id, user.id)

    assert question is None





def create_test_user(username, email):
    user = User(username=username, email=email)
    user.set_password("StrongPass123!")

    db.session.add(user)
    db.session.commit()

    return user


def create_test_quiz_data():
    return {
        "questions": [
            {"correct_option": "A"} for _ in range(10)
        ]
    }


def create_test_quiz_session(user):
    quiz_data = create_test_quiz_data()

    return create_quiz_session(
        user.id, quiz_data, None, "built_in", 10
    )





def test_complete_quiz_creates_attempt_and_completes_session():

    user = create_test_user("owner", "owner@example.com")

    session = create_test_quiz_session(user)

    user_answers = ["A"] * 8 + ["B"] * 2

    attempt = complete_quiz(session.id, user.id, user_answers)

    db.session.refresh(session)

    assert attempt is not None
    assert attempt.score == 8
    assert attempt.total_questions == 10

    assert session.status == "completed"
    assert session.user_answers == user_answers
    assert session.completed_at is not None

    saved_attempt = db.session.get(QuizAttempt, attempt.id)

    assert saved_attempt is not None
    assert saved_attempt.user_id == user.id


def test_complete_quiz_prevents_duplicate_submission():

    user = create_test_user("owner", "owner@example.com")

    session = create_test_quiz_session(user)

    user_answers = ["A"] * 10

    first_attempt = complete_quiz(
        session.id, user.id, user_answers
    )

    second_attempt = complete_quiz(
        session.id, user.id, user_answers
    )

    assert first_attempt is not None
    assert second_attempt is None

    assert session.status == "completed"

    attempt_count = QuizAttempt.query.filter_by(
        quiz_session_id=session.id
    ).count()

    assert attempt_count == 1


def test_complete_quiz_rejects_another_user():

    owner = create_test_user("owner", "owner@example.com")

    another_user = create_test_user(
        "anotheruser", "another@example.com"
    )

    session = create_test_quiz_session(owner)

    user_answers = ["A"] * 10

    attempt = complete_quiz(
        session.id, another_user.id, user_answers
    )

    assert attempt is None
    assert session.status == "in_progress"

    assert QuizAttempt.query.count() == 0


def test_complete_quiz_rejects_nonexistent_session():

    user = create_test_user("owner", "owner@example.com")

    user_answers = ["A"] * 10

    attempt = complete_quiz(
        9999, user.id, user_answers
    )

    assert attempt is None
    assert QuizAttempt.query.count() == 0


def test_complete_quiz_rejects_terminated_session():

    user = create_test_user("owner", "owner@example.com")

    session = create_test_quiz_session(user)

    session.status = "terminated"
    db.session.commit()

    user_answers = ["A"] * 10

    attempt = complete_quiz(
        session.id, user.id, user_answers
    )

    assert attempt is None
    assert session.status == "terminated"

    assert QuizAttempt.query.count() == 0



@pytest.mark.parametrize("user_answers", [
    ["A"] * 9,
    ["A"] * 9 + ["E"],
    "AAAAAAAAAA"
])

def test_complete_quiz_rejects_invalid_answers(user_answers):

    user = create_test_user("owner", "owner@example.com")

    session = create_test_quiz_session(user)

    with pytest.raises(ValueError):
        complete_quiz(session.id, user.id, user_answers)

    db.session.refresh(session)

    assert session.status == "in_progress"
    assert session.user_answers is None
    assert session.completed_at is None

    assert QuizAttempt.query.count() == 0    


def test_terminate_quiz_session_successfully():

    user = create_test_user("owner", "owner@example.com")
    session = create_test_quiz_session(user)
    terminated_session = terminate_quiz_session(
        session.id, user.id
    )
    db.session.refresh(session)
    assert terminated_session is not None
    assert terminated_session.id == session.id
    assert session.status == "terminated"



def test_terminate_quiz_session_rejects_another_user():

    owner = create_test_user("owner", "owner@example.com")

    another_user = create_test_user(
        "anotheruser", "another@example.com"
    )

    session = create_test_quiz_session(owner)

    terminated_session = terminate_quiz_session(
        session.id, another_user.id
    )

    assert terminated_session is None
    assert session.status == "in_progress"



def test_terminate_quiz_session_rejects_nonexistent_session():

    user = create_test_user("owner", "owner@example.com")

    terminated_session = terminate_quiz_session(
        9999, user.id
    )

    assert terminated_session is None    

@pytest.mark.parametrize("status", ["completed", "terminated"])
def test_terminate_quiz_session_rejects_non_progress_status(status):

    user = create_test_user("owner", "owner@example.com")

    session = create_test_quiz_session(user)

    session.status = status
    db.session.commit()

    terminated_session = terminate_quiz_session(
        session.id, user.id
    )

    assert terminated_session is None
    assert session.status == status






# ============================================================
# 1. SAVE QUIZ ANSWERS
# ============================================================

def test_save_quiz_answers_successfully():

    user = create_test_user("owner", "owner@example.com")

    session = create_test_quiz_session(user)

    user_answers = ["A", "B", "C", "D", "A",
                    "B", "C", "D", "A", "B"]

    saved_session = save_quiz_answers(
        session.id, user.id, user_answers
    )

    db.session.refresh(session)

    assert saved_session is not None
    assert saved_session.id == session.id
    assert session.user_answers == user_answers


def test_save_quiz_answers_rejects_another_user():

    owner = create_test_user("owner", "owner@example.com")

    another_user = create_test_user(
        "anotheruser", "another@example.com"
    )

    session = create_test_quiz_session(owner)

    user_answers = ["A"] * 10

    saved_session = save_quiz_answers(
        session.id, another_user.id, user_answers
    )

    assert saved_session is None
    assert session.user_answers is None
    assert session.status == "in_progress"


def test_save_quiz_answers_rejects_nonexistent_session():

    user = create_test_user("owner", "owner@example.com")

    saved_session = save_quiz_answers(
        9999, user.id, ["A"] * 10
    )

    assert saved_session is None


@pytest.mark.parametrize("status", ["completed", "terminated"])
def test_save_quiz_answers_rejects_inactive_session(status):

    user = create_test_user("owner", "owner@example.com")

    session = create_test_quiz_session(user)

    session.status = status
    db.session.commit()

    user_answers = ["A"] * 10

    saved_session = save_quiz_answers(
        session.id, user.id, user_answers
    )

    assert saved_session is None
    assert session.user_answers is None
    assert session.status == status


# ============================================================
# 2. GET USER QUIZ HISTORY
# ============================================================

def test_get_user_quiz_history_returns_latest_ten_user_attempts():

    owner = create_test_user("owner", "owner@example.com")

    another_user = create_test_user(
        "anotheruser", "another@example.com"
    )

    base_time = datetime(2026, 1, 1, tzinfo=timezone.utc)

    owner_attempts = []

    # Create 12 attempts for the owner.
    for i in range(12):

        attempt = QuizAttempt(
            user_id=owner.id,
            quiz_session_id=None,
            score=i % 11,
            total_questions=10,
            created_at=base_time + timedelta(minutes=i)
        )

        owner_attempts.append(attempt)

    # Create a newer attempt belonging to another user.
    another_attempt = QuizAttempt(
        user_id=another_user.id,
        quiz_session_id=None,
        score=8,
        total_questions=10,
        created_at=base_time + timedelta(days=1)
    )

    db.session.add_all(owner_attempts + [another_attempt])
    db.session.commit()

    history = get_user_quiz_history(owner.id).all()

    expected_attempts = sorted(
        owner_attempts,
        key=lambda attempt: attempt.created_at,
        reverse=True
    )[:10]

    assert len(history) == 10

    # History must contain only the owner's attempts.
    assert all(attempt.user_id == owner.id for attempt in history)

    # History must be ordered from newest to oldest.
    assert [attempt.id for attempt in history] == [
        attempt.id for attempt in expected_attempts
    ]


def test_get_user_quiz_history_returns_empty_history():

    user = create_test_user("owner", "owner@example.com")

    history = get_user_quiz_history(user.id).all()

    assert history == []


# ============================================================
# 3. GET QUESTIONS BY CATEGORY
# ============================================================

def create_test_question(category, index, is_active=True):

    question = Question(
        category=category,
        question=f"{category} test question {index}",
        options={
            "A": "Option A",
            "B": "Option B",
            "C": "Option C",
            "D": "Option D"
        },
        correct_option="A",
        explanation="Test explanation.",
        question_hash=f"test-{category}-{index}",
        is_active=is_active
    )

    db.session.add(question)

    return question


def register_sqlite_rand_function():

    # MySQL provides RAND(), whereas SQLite does not.
    # Register a test-only equivalent on the active connection.
    connection = db.session.connection()

    sqlite_connection = connection.connection.driver_connection

    sqlite_connection.create_function(
        "rand", 0, lambda: 0.5
    )


def test_get_questions_by_category_returns_active_questions():

    # Create 12 active Genetics questions.
    for i in range(12):
        create_test_question("Genetics", i)

    # Add questions from another category.
    for i in range(5):
        create_test_question("Microbiology", i)

    # Add an inactive question in the requested category.
    create_test_question("Genetics", 12, is_active=False)

    db.session.commit()

    register_sqlite_rand_function()

    questions = get_questions_by_category("Genetics", 10)

    assert questions is not None
    assert len(questions) == 10

    assert all(
        question.category == "Genetics"
        for question in questions
    )

    assert all(
        question.is_active is True
        for question in questions
    )


def test_get_questions_by_category_rejects_insufficient_questions():

    # Only 9 active questions are available.
    for i in range(9):
        create_test_question("Genetics", i)

    # Inactive questions must not be counted.
    for i in range(2):
        create_test_question("Genetics", 10 + i, is_active=False)

    db.session.commit()

    questions = get_questions_by_category("Genetics", 10)

    assert questions is None


# ============================================================
# 4. PREPARE QUIZ DATA
# ============================================================

def test_prepare_quiz_data_converts_questions_into_dictionary():

    question_one = create_test_question("Genetics", 1)
    question_two = create_test_question("Biochemistry", 2)

    db.session.commit()

    questions = [question_one, question_two]

    quiz_data = prepare_quiz_data(questions)

    assert isinstance(quiz_data, dict)
    assert "questions" in quiz_data
    assert len(quiz_data["questions"]) == 2

    assert quiz_data["questions"] == [
        {
            "question": question_one.question,
            "options": question_one.options,
            "correct_option": question_one.correct_option,
            "explanation": question_one.explanation
        },
        {
            "question": question_two.question,
            "options": question_two.options,
            "correct_option": question_two.correct_option,
            "explanation": question_two.explanation
        }
    ]


def test_prepare_quiz_data_handles_empty_question_list():

    quiz_data = prepare_quiz_data([])

    assert quiz_data == {
        "questions": []
    }



