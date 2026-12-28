from app.services.quiz_service import grade_quiz, create_quiz_session, get_quiz_session_for_user, get_attempt_questions, complete_quiz,terminate_quiz_session
import pytest
from app.extensions import db
from app.models import User,QuizSession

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
    with pytest.raises(ValueError, match = "Inavalid Response"):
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


def all_correct_answer_score():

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



def all_wrong_answer_score():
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
    assert saved_session.source_type == "Built_in"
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

    another_user = User(
        username="anotheruser",
        email="another@example.com"
    )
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
    assert "question" in quiz_data.questions[0]
    assert "options" in  quiz_data.questions[0]
    assert "correct_options" not in  quiz_data.questions[0]
    assert "explanation" not in  quiz_data.questions[0]



def test_get_attempt_questions_restrict_another_user():

    user = User(username = "name" , email = "mail@example.com")
    user.set_password("StrongPassword123!")

    another_user = User(username = "another", email = "another@example.com")
    another_user.set_password("StrongerPass321!")

    db.session.add([user, another_user])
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



@pytest.mark.parametrize(["completed", "terminated"])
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

    session.status = status()
    db.session.commit()

    question = get_attempt_questions(session.id, user.id)

    assert question is None
    