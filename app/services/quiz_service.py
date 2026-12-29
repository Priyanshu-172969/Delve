
# This Particular file act as a quiz manager.
#It manages the entire lifecycle of a quiz after its questions have been generated.
# It doesn't generate questions. It doesn't extract documents. It doesn't define database tables.
# It manages the quiz: creating it, retrieving it, saving answers, grading it, completing it and retrieving its history.
# That's its job.


from app.extensions import db
from app.models import QuizSession, QuizAttempt, Question, utc_now
from datetime import datetime

def create_quiz_session(user_id, quiz_data, source_filename, source_type, question_count):  #This function takes quiz_data and creates a QuizSession database record.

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
     #Retrieves a quiz using get_quiz_session_for_user() and prepares safe question data for the attempt interface. Creates a dictionary(safe_question) such that question and options are only visible.

    user_session = get_quiz_session_for_user(quiz_id, user_id)

    if not user_session:
        return None
    
    if user_session.status != "in_progress" :
        return None

    

    
    questions = user_session.quiz_data["questions"]
    attempt_questions = []

    for question in questions:
        safe_question = {
            "question": question["question"],
            "options": question["options"].copy()
        }

        attempt_questions.append(safe_question)

    return attempt_questions



def save_quiz_answers(quiz_id, user_id, user_answers):
    session = get_quiz_session_for_user(quiz_id, user_id)
    if not session :
        return None

    if session.status != "in_progress":
        return None
    
    session.user_answers = user_answers
    db.session.commit()
    return session


def terminate_quiz_session(quiz_id, user_id):
    user_session = get_quiz_session_for_user(quiz_id, user_id)

    if not user_session:
        return None

    if user_session.status != "in_progress":
        return None

    user_session.status = "terminated"
    db.session.commit()
    return user_session



def grade_quiz(quiz_data, user_answers):

    if not isinstance(user_answers, list):
        raise ValueError("Answers must be provided in form of a list")
    
    questions = quiz_data["questions"]
    
    if len(user_answers) != len(questions):
        raise ValueError("Answer count does not match question count")
    
    for answer in user_answers:
        if answer not in ['A','B','C','D',None]:
            raise ValueError("Invalid Response")
        
    count_correct = 0
    for index, answer in enumerate(user_answers):
        correct_option = questions[index]["correct_option"]
        if answer == correct_option:
            count_correct += 1

    return count_correct



def complete_quiz(quiz_id, user_id, user_answers):
    session = get_quiz_session_for_user(quiz_id, user_id)
    if not session:
        return None
    
    # Prevent duplicate submissions.
    if session.status != "in_progress":
        return None
    
    try:
        score = grade_quiz(session.quiz_data, user_answers)

        # 2. Update the existing QuizSession.
        
        session.user_answers = user_answers
        session.status = "completed"
        session.completed_at = utc_now()

        # 3. Create a completed QuizAttempt.
        attempt = QuizAttempt(
            user_id=user_id,
            quiz_session_id=session.id,
            score=score,
            total_questions=session.question_count
        )

        # 4. Add the new record.
        db.session.add(attempt)
        db.session.commit()
        return attempt  
    
    except Exception :
        db.session.rollback()
        raise 



def get_user_quiz_history(user_id):
    history = QuizAttempt.query.filter_by(user_id = user_id).order_by(QuizAttempt.created_at.desc()).limit(10)     
    return history 


def get_questions_by_category(category, question_count):
    query = Question.query.filter_by(category = category, is_active = True)
    if query.count() < question_count :
        return None
    questions = query.order_by(db.func.rand()).limit(question_count).all()

    return questions
 
def prepare_quiz_data(questions):
    quiz_data = { "questions" : [] }
    for q in questions:
        question_data = {
            "question": q.question,
            "options": q.options,
            "correct_option" : q.correct_option,
            "explanation" : q.explanation     
        }
        quiz_data["questions"].append(question_data)

    return quiz_data
