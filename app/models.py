from app.extensions import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash    # pronounce : verk-soyg
from datetime import datetime, timezone
from sqlalchemy.types import TypeDecorator, DateTime
from sqlalchemy import CheckConstraint

class UTCDateTime(TypeDecorator):    
    impl = DateTime
    cache_ok = True

      # This custom UTCDateTime understands datetime values AND performs timezone conversion.
      #- astimezone(): Converts a datetime into another timezone.
      #- replace(tzinfo=...): Attaches or removes timezone information without changing the clock reading.

    def process_bind_param(self, value, dialect):  #Converts to UTC and removes timezone information.
        if value is None:
            return None
        
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("Timezone-aware datetime is required.")
        
        return value.astimezone(timezone.utc).replace(tzinfo = None)
    
    def process_result_value(self, value, dialect): #Attaches UTC timezone information.
        if value is None:
            return None
        return value.replace(tzinfo = timezone.utc)

        
def utc_now():
    return datetime.now(timezone.utc)


    
class User(UserMixin, db.Model):

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(255), nullable=False, unique=True)
    email = db.Column(db.String(255), nullable=False, unique=True)
    password_hash = db.Column(db.String(255), nullable=False)

    quiz_attempts = db.relationship(
        "QuizAttempt",
        back_populates="user"
    )
    quiz_sessions = db.relationship(
        "QuizSession",
        back_populates = "user"
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)





    
#- QuizSession represents a quiz that the user is currently taking.
#-QuizAttempt represents a quiz that the user has completed and submitted.

class QuizAttempt(db.Model):

    __tablename__ = "quiz_attempts"

    __table_args__ = (
        CheckConstraint(
            "score >= 0",
            name = "ck_quiz_attempt_score_nonnegative" 
        ),
        CheckConstraint(
            "total_questions > 0",
            name = "ck_quiz_attempts_total_positive"
        ),
        CheckConstraint(
            "score <= total_questions",
            name = "ck_quiz_attempts_score_within_total"
        ),

    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    quiz_session_id = db.Column(db.Integer, db.ForeignKey("quiz_sessions.id"), nullable = True, unique = True)
    score = db.Column(db.Integer, nullable=False)
    total_questions = db.Column(db.Integer, nullable=False)
    created_at = db.Column(UTCDateTime(), default = utc_now, nullable = True )

    user = db.relationship(
        "User",
        back_populates="quiz_attempts"
    )
    quiz_sessions = db.relationship(
        "QuizSession",
        back_populates = "quiz_attempts"
    )






class QuizSession(db.Model):

    __tablename__ = "quiz_sessions"

    __table_args__ = (
        CheckConstraint(
            "status IN ('in_progress', 'completed', 'terminated')",
            name="ck_quiz_sessions_valid_status"
        ),
        CheckConstraint(
            "question_count IN (10, 20, 30)",
            name="ck_quiz_sessions_valid_question_count"
        ),
        CheckConstraint(
            "source_type IN ('built_in', 'PDF', 'DOCX', 'TXT')",
            name="ck_quiz_sessions_valid_source_type"
        ),
    )
    
    id = db.Column(db.Integer, primary_key = True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"),nullable = False)
    quiz_data = db.Column(db.JSON, nullable = False)
    user_answers = db.Column(db.JSON, nullable = True)
    source_filename =  db.Column(db.String(255), nullable = True)
    source_type =db.Column(db.String(10), nullable = False)
    question_count =db.Column(db.Integer, nullable = False)
    status =db.Column(db.String(20), nullable = False, default = "in_progress")
    created_at =db.Column(UTCDateTime(), default = utc_now, nullable = False)
    completed_at = db.Column(UTCDateTime(), nullable = True)

    user = db.relationship(
        "User",
        back_populates = "quiz_sessions"
    )

    quiz_attempts = db.relationship(
        "QuizAttempt",
        back_populates = "quiz_sessions",
        uselist = False         #uselist=False : tells SQLAlchemy that the relationship should return one object rather than a list of objects.
    )


class Question(db.Model):

    __tablename__ = "questions"

    __table_args__ = (
        CheckConstraint(
            "correct_option IN ('A', 'B', 'C', 'D')",
            name="ck_questions_valid_correct_option"
        ),
    )

    id = db.Column(db.Integer, primary_key = True)
    category = db.Column(db.String(64),nullable = False)
    question = db.Column(db.Text, nullable = False)
    options = db.Column(db.JSON, nullable = False)
    correct_option = db.Column(db.String(1),nullable = False)
    explanation = db.Column(db.Text, nullable = False)
    question_hash = db.Column(db.String(64), unique = True, nullable = False)
    is_active = db.Column(db.Boolean,default = True, nullable = False)
    created_at = db.Column(UTCDateTime(), default = utc_now ,nullable = False)


    

@login_manager.user_loader
def load_user(user_id):
    try:
        return db.session.get(User, int(user_id))
    except (TypeError, ValueError):
        return None


# Function	Responsibility
# login_user(user)	Logs the user in
# load_user(user_id)	Retrieves the user from the database using their session ID
# current_user	Gives your application access to the currently authenticated user    


 # ============================================================
# UTC DATETIME HANDLING
# ============================================================
#
# MySQL DATETIME stores date and time values without preserving
# timezone information.
#
# To maintain consistency, DELVE stores all timestamps in UTC.
#
# UTCDateTime is a custom SQLAlchemy type created using
# TypeDecorator. It extends the normal DateTime type with
# automatic timezone conversion.
#
# 1. impl = DateTime
#    Specifies the underlying SQLAlchemy database type.
#
# 2. cache_ok = True
#    Indicates that this custom type is safe for SQLAlchemy's
#    SQL statement compilation cache.
#
# 3. process_bind_param()
#    Runs when Python sends a datetime value to the database.
#    - Rejects timestamps without timezone information.
#    - Converts the timestamp to UTC.
#    - Removes timezone metadata before MySQL storage.
#
# 4. process_result_value()
#    Runs when SQLAlchemy retrieves a datetime from the database.
#    - Attaches UTC timezone information to the retrieved value.
#    - Does not change the stored clock reading.
#
# 5. utc_now()
#    Returns the current timezone-aware UTC datetime.
#
# RESULT:
# All timestamps are stored consistently in UTC, regardless
# of the user's local timezone.
# ============================================================