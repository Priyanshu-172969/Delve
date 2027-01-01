import json
import pytest

from types import SimpleNamespace
from unittest.mock import Mock

import app.services.ai_service as ai_service

from app.services.ai_service import (
    QuizGenerationError,
    generate_quiz,
    validate_quiz_data
)


# ============================================================
# HELPER FUNCTION
# ============================================================

def create_valid_quiz_data(question_count=10):

    questions = []

    expected_9_10 = question_count // 5
    expected_7_8 = question_count - expected_9_10

    for i in range(question_count):

        difficulty = 7 if i < expected_7_8 else 9

        question = {
            "question": f"Test question {i}",
            "difficulty_score": difficulty,
            "options": {
                "A": "Option A",
                "B": "Option B",
                "C": "Option C",
                "D": "Option D"
            },
            "correct_option": "A",
            "explanation": "This is the correct explanation."
        }

        questions.append(question)

    return {"questions": questions}


# ============================================================
# 1. VALIDATE QUIZ DATA
# ============================================================

def test_validate_quiz_data_accepts_valid_data():

    quiz_data = create_valid_quiz_data(10)

    result = validate_quiz_data(quiz_data, 10)

    assert result is None


@pytest.mark.parametrize("question_count", ["10", 10.0, True])

def test_validate_quiz_data_rejects_non_integer_question_count(question_count):

    quiz_data = create_valid_quiz_data()

    with pytest.raises(ValueError, match="must be an integer"):
        validate_quiz_data(quiz_data, question_count)


@pytest.mark.parametrize("question_count", [0, 5, 15, 40])

def test_validate_quiz_data_rejects_unsupported_question_count(question_count):

    quiz_data = create_valid_quiz_data()

    with pytest.raises(ValueError, match="10, 20, or 30"):
        validate_quiz_data(quiz_data, question_count)


@pytest.mark.parametrize("quiz_data", [None, [], "quiz"])

def test_validate_quiz_data_rejects_non_dictionary_data(quiz_data):

    with pytest.raises(ValueError, match="Dictionary"):
        validate_quiz_data(quiz_data, 10)


def test_validate_quiz_data_rejects_extra_top_level_fields():

    quiz_data = create_valid_quiz_data()

    quiz_data["extra"] = "Unexpected data"

    with pytest.raises(ValueError, match="Unexpected fields"):
        validate_quiz_data(quiz_data, 10)


def test_validate_quiz_data_rejects_questions_not_in_list():

    quiz_data = {
        "questions": "This is not a list"
    }

    with pytest.raises(ValueError, match="list"):
        validate_quiz_data(quiz_data, 10)


def test_validate_quiz_data_rejects_wrong_question_count():

    quiz_data = create_valid_quiz_data(10)

    with pytest.raises(ValueError, match="Expected questions"):
        validate_quiz_data(quiz_data, 20)


def test_validate_quiz_data_rejects_non_dictionary_question():

    quiz_data = create_valid_quiz_data()

    quiz_data["questions"][0] = None

    with pytest.raises(ValueError, match="must be a dictionary"):
        validate_quiz_data(quiz_data, 10)


@pytest.mark.parametrize("field_type", ["missing", "extra"])

def test_validate_quiz_data_rejects_incorrect_question_fields(field_type):

    quiz_data = create_valid_quiz_data()

    if field_type == "missing":
        del quiz_data["questions"][0]["explanation"]

    else:
        quiz_data["questions"][0]["extra"] = "Unexpected field"

    with pytest.raises(ValueError, match="Unexpected or missing"):
        validate_quiz_data(quiz_data, 10)


def test_validate_quiz_data_rejects_empty_question():

    quiz_data = create_valid_quiz_data()

    quiz_data["questions"][0]["question"] = "   "

    with pytest.raises(ValueError, match="non-empty string"):
        validate_quiz_data(quiz_data, 10)


def test_validate_quiz_data_rejects_non_dictionary_options():

    quiz_data = create_valid_quiz_data()

    quiz_data["questions"][0]["options"] = "Options"

    with pytest.raises(ValueError, match="Options must be a dictionary"):
        validate_quiz_data(quiz_data, 10)


def test_validate_quiz_data_rejects_missing_options():

    quiz_data = create_valid_quiz_data()

    del quiz_data["questions"][0]["options"]["D"]

    with pytest.raises(ValueError, match="exactly A, B, C and D"):
        validate_quiz_data(quiz_data, 10)


def test_validate_quiz_data_rejects_empty_options():

    quiz_data = create_valid_quiz_data()

    quiz_data["questions"][0]["options"]["B"] = " "

    with pytest.raises(ValueError, match="cant be empty"):
        validate_quiz_data(quiz_data, 10)


def test_validate_quiz_data_rejects_invalid_correct_option():

    quiz_data = create_valid_quiz_data()

    quiz_data["questions"][0]["correct_option"] = "E"

    with pytest.raises(ValueError, match="Correct option"):
        validate_quiz_data(quiz_data, 10)


def test_validate_quiz_data_rejects_empty_explanation():

    quiz_data = create_valid_quiz_data()

    quiz_data["questions"][0]["explanation"] = ""

    with pytest.raises(ValueError, match="Explanation"):
        validate_quiz_data(quiz_data, 10)


@pytest.mark.parametrize("difficulty", [True, 7.5])

def test_validate_quiz_data_rejects_non_integer_difficulty(difficulty):

    quiz_data = create_valid_quiz_data()

    quiz_data["questions"][0]["difficulty_score"] = difficulty

    with pytest.raises(ValueError, match="must be an integer"):
        validate_quiz_data(quiz_data, 10)


def test_validate_quiz_data_rejects_out_of_range_difficulty():

    quiz_data = create_valid_quiz_data()

    quiz_data["questions"][0]["difficulty_score"] = 6

    with pytest.raises(ValueError, match="Quetion not accepted"):
        validate_quiz_data(quiz_data, 10)


def test_validate_quiz_data_rejects_wrong_difficulty_distribution():

    quiz_data = create_valid_quiz_data()

    for question in quiz_data["questions"]:
        question["difficulty_score"] = 7

    with pytest.raises(ValueError, match="Invalid Quiz"):
        validate_quiz_data(quiz_data, 10)


@pytest.mark.parametrize("question_count", [10, 20, 30])

def test_validate_quiz_data_accepts_all_supported_question_counts(question_count):

    quiz_data = create_valid_quiz_data(question_count)

    result = validate_quiz_data(quiz_data, question_count)

    assert result is None


# ============================================================
# 2. HELPER FUNCTIONS FOR AI GENERATION TESTS
# ============================================================

def create_fake_response(content, finish_reason="stop"):

    choice = SimpleNamespace(
        finish_reason=finish_reason,
        message=SimpleNamespace(content=content)
    )

    return SimpleNamespace(choices=[choice])


def create_fake_client(response):

    create_request = Mock(return_value=response)

    fake_client = SimpleNamespace(
        chat=SimpleNamespace(
            completions=SimpleNamespace(
                create=create_request
            )
        )
    )

    return fake_client, create_request


# ============================================================
# 3. GENERATE QUIZ
# ============================================================

@pytest.mark.parametrize("question_count", ["10", 10.0, True])

def test_generate_quiz_rejects_non_integer_question_count(
    monkeypatch, question_count
):

    with pytest.raises(ValueError, match="must be an integer"):
        generate_quiz("Some study material", question_count)


def test_generate_quiz_rejects_unsupported_question_count():

    with pytest.raises(ValueError, match="10, 20, or 30"):
        generate_quiz("Some study material", 15)


@pytest.mark.parametrize("source_text", [None, "", "   ", 123])

def test_generate_quiz_rejects_invalid_source_text(source_text):

    with pytest.raises(ValueError, match="non-empty string"):
        generate_quiz(source_text, 10)


def test_generate_quiz_rejects_missing_api_key(monkeypatch):

    monkeypatch.delenv("GROQ_API_KEY", raising=False)

    monkeypatch.setattr(ai_service, "client", None)

    with pytest.raises(QuizGenerationError, match="No valid API key"):
        generate_quiz("Some study material", 10)


def test_generate_quiz_returns_valid_quiz(monkeypatch):

    quiz_data = create_valid_quiz_data(10)

    response = create_fake_response(json.dumps(quiz_data))

    fake_client, create_request = create_fake_client(response)

    monkeypatch.setenv("GROQ_API_KEY", "test_api_key")

    monkeypatch.setattr(ai_service, "client", fake_client)

    result = generate_quiz("DNA stores genetic information.", 10)

    assert result == quiz_data

    create_request.assert_called_once()

    request_arguments = create_request.call_args.kwargs

    schema = request_arguments["response_format"]["json_schema"]["schema"]

    assert schema["properties"]["questions"]["minItems"] == 10
    assert schema["properties"]["questions"]["maxItems"] == 10


def test_generate_quiz_rejects_empty_api_response(monkeypatch):

    response = SimpleNamespace(choices=[])

    fake_client, create_request = create_fake_client(response)

    monkeypatch.setenv("GROQ_API_KEY", "test_api_key")

    monkeypatch.setattr(ai_service, "client", fake_client)

    with pytest.raises(QuizGenerationError, match="empty response"):
        generate_quiz("Some study material", 10)


def test_generate_quiz_rejects_token_limit(monkeypatch):

    response = create_fake_response(
        content="Some content",
        finish_reason="length"
    )

    fake_client, create_request = create_fake_client(response)

    monkeypatch.setenv("GROQ_API_KEY", "test_api_key")

    monkeypatch.setattr(ai_service, "client", fake_client)

    with pytest.raises(QuizGenerationError, match="token limit"):
        generate_quiz("Some study material", 10)


def test_generate_quiz_rejects_empty_content(monkeypatch):

    response = create_fake_response("   ")

    fake_client, create_request = create_fake_client(response)

    monkeypatch.setenv("GROQ_API_KEY", "test_api_key")

    monkeypatch.setattr(ai_service, "client", fake_client)

    with pytest.raises(QuizGenerationError, match="empty quiz content"):
        generate_quiz("Some study material", 10)


def test_generate_quiz_rejects_invalid_json(monkeypatch):

    response = create_fake_response("This is not JSON")

    fake_client, create_request = create_fake_client(response)

    monkeypatch.setenv("GROQ_API_KEY", "test_api_key")

    monkeypatch.setattr(ai_service, "client", fake_client)

    with pytest.raises(QuizGenerationError, match="invalid JSON"):
        generate_quiz("Some study material", 10)


def test_generate_quiz_rejects_invalid_generated_quiz(monkeypatch):

    response = create_fake_response(
        json.dumps({"questions": []})
    )

    fake_client, create_request = create_fake_client(response)

    monkeypatch.setenv("GROQ_API_KEY", "test_api_key")

    monkeypatch.setattr(ai_service, "client", fake_client)

    with pytest.raises(QuizGenerationError, match="failed DELVE"):
        generate_quiz("Some study material", 10)