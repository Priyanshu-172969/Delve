from app.extensions import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash    # pronounce : verk-soyg
from datetime import datetime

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

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    quiz_session_id = db.Column(db.Integer, db.ForeignKey("quiz_sessions.id"), nullable = True, unique = True)
    score = db.Column(db.Integer, nullable=False)
    total_questions = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default = datetime.utcnow, nullable = True )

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
    
    id = db.Column(db.Integer, primary_key = True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"),nullable = False)
    quiz_data = db.Column(db.JSON, nullable = False)
    user_answers = db.Column(db.JSON, nullable = True)
    source_filename =  db.Column(db.String(255), nullable = True)
    source_type =db.Column(db.String(10), nullable = False)
    question_count =db.Column(db.Integer, nullable = False)
    status =db.Column(db.String(20), nullable = False, default = "in_progress")
    created_at =db.Column(db.DateTime, default = datetime.utcnow, nullable = False)
    completed_at = db.Column(db.DateTime, nullable = True)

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

    id = db.Column(db.Integer, primary_key = True)
    category = db.Column(db.String(64),nullable = False)
    question = db.Column(db.Text, nullable = False)
    options = db.Column(db.JSON, nullable = False)
    correct_option = db.Column(db.String(1),nullable = False)
    explanation = db.Column(db.Text, nullable = False)
    question_hash = db.Column(db.String(64), unique = True, nullable = False)
    is_active = db.Column(db.Boolean,default = True, nullable = False)
    created_at = db.Column(db.DateTime, default = datetime.utcnow, nullable = False)


    

@login_manager.user_loader
def load_user(user_id):
    try:
        return db.session.get(User, int(user_id))
    except (TypeError, ValueError):
        return None
 