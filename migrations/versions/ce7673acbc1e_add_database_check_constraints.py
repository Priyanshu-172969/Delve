"""add database check constraints

Revision ID: ce7673acbc1e
Revises: 2cafd15baa50
Create Date: 2026-12-26 12:02:55.900224

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'ce7673acbc1e'
down_revision = '2cafd15baa50'
branch_labels = None
depends_on = None


def upgrade():

    # QuizAttempt constraints
    op.create_check_constraint(
        "ck_quiz_attempt_score_nonnegative",
        "quiz_attempts",
        "score >= 0"
    )

    op.create_check_constraint(
        "ck_quiz_attempts_total_positive",
        "quiz_attempts",
        "total_questions > 0"
    )

    op.create_check_constraint(
        "ck_quiz_attempts_score_within_total",
        "quiz_attempts",
        "score <= total_questions"
    )

    # QuizSession constraints
    op.create_check_constraint(
        "ck_quiz_sessions_valid_status",
        "quiz_sessions",
        "status IN ('in_progress', 'completed', 'terminated')"
    )

    op.create_check_constraint(
        "ck_quiz_sessions_valid_question_count",
        "quiz_sessions",
        "question_count IN (10, 20, 30)"
    )

    op.create_check_constraint(
        "ck_quiz_sessions_valid_source_type",
        "quiz_sessions",
        "source_type IN ('built_in', 'PDF', 'DOCX', 'TXT')"
    )

    # Question constraints
    op.create_check_constraint(
        "ck_questions_valid_correct_option",
        "questions",
        "correct_option IN ('A', 'B', 'C', 'D')"
    )

def downgrade():

    op.drop_constraint(
        "ck_questions_valid_correct_option",
        "questions",
        type_="check"
    )

    op.drop_constraint(
        "ck_quiz_sessions_valid_source_type",
        "quiz_sessions",
        type_="check"
    )

    op.drop_constraint(
        "ck_quiz_sessions_valid_question_count",
        "quiz_sessions",
        type_="check"
    )

    op.drop_constraint(
        "ck_quiz_sessions_valid_status",
        "quiz_sessions",
        type_="check"
    )

    op.drop_constraint(
        "ck_quiz_attempts_score_within_total",
        "quiz_attempts",
        type_="check"
    )

    op.drop_constraint(
        "ck_quiz_attempts_total_positive",
        "quiz_attempts",
        type_="check"
    )

    op.drop_constraint(
        "ck_quiz_attempt_score_nonnegative",
        "quiz_attempts",
        type_="check"
    )
