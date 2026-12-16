from app.extensions import db
from app.models import QuizSession, QuizAttempt
from datetime import datetime

def create_quiz_session(user_id, quiz_data, source_filename, source_type, question_count):

    quiz_session = QuizSession(user_id = user_id, quiz_data = quiz_data, source_filename = source_filename, source_type = source_type, question_count= question_count)
    db.session.add(quiz_session)
    db.session.commit()
    return quiz_session

def get_quiz_session_for_user(quiz_id, user_id):

    user_info = QuizSession.query.filter_by(id = quiz_id, user_id = user_id).first()
    if user_info:
        return user_info
    else:
        return None

def get_attempt_questions(quiz_id , user_id):
    user_session = get_quiz_session_for_user(quiz_id, user_id)
    if not user_session:
        return None
    else:
        return user_session.quiz_data["questions"] 

def save_quiz_answers(quiz_id, user_id, user_answers):
    session = get_quiz_session_for_user(quiz_id, user_id)
    if not session :
        return None
    session.user_answers = user_answers
    db.session.commit()
    return session


