
from flask import Blueprint, render_template, request, redirect, url_for, abort, jsonify
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app.services.document_service import extract_document_text
from app.services.ai_service import generate_quiz, QuizGenerationError
from app.services.quiz_service import create_quiz_session, get_attempt_questions, complete_quiz, get_user_quiz_history,get_questions_by_category,prepare_quiz_data, terminate_quiz_session

quizzes = Blueprint("quizzes", __name__)


QUIZ_CATEGORIES = [
    "Genetics",
    "Molecular Biology",
    "Microbiology",
    "Biochemistry",
    "Bioinformatics"
]

QUESTION_COUNTS = [ "10", "20", "30"]



@quizzes.route("/create", methods = ['GET','POST'])
@login_required
def create():
    selected_category = ""
    selected_count = ""
    error = None
    success = None
    
    if request.method == 'POST':
        selected_category = request.form.get("category", "").strip()
        selected_count = request.form.get("question_count","").strip()

        if selected_category  not in QUIZ_CATEGORIES:
            error = "Please Select a valid category"
        elif selected_count not in  QUESTION_COUNTS:
            error = "Please Select a valid question count"
        else:    
            question_count = int(selected_count)
            questions = get_questions_by_category(selected_category, question_count)
            if questions is None:
               error = "Not enough questions available in this category."
            else :
                success = "Quiz Configuration accepted! Ready to generate your quiz" 
                quiz_data =  prepare_quiz_data(questions)  
                quiz_session = create_quiz_session(current_user.id, quiz_data, None, "built_in", question_count)

                return redirect(url_for("quizzes.quiz_attempt",quiz_id = quiz_session.id))
        
    return render_template("quizzes/create.html",categories=QUIZ_CATEGORIES, question_counts=QUESTION_COUNTS, selected_category = selected_category
    ,selected_count = selected_count,error = error,success = success)



@quizzes.route("/history")
@login_required
def history():
    quiz_history = get_user_quiz_history(current_user.id).all()
    return render_template("quizzes/history.html", quiz_history = quiz_history)




@quizzes.route("/document-upload", methods=["GET", "POST"])
@login_required
def document_upload():

    if request.method == "GET":
        return render_template(
            "quizzes/document_upload.html",
            error=None,
            upload_success=False
        )

    selected_count = request.form.get("question_count","").strip()
    if selected_count not in QUESTION_COUNTS:
        return render_template("quizzes/document_upload.html", error = "Please select valid question number", upload_success = False), 400
    
    question_count = int(selected_count)

    
    uploaded_file = request.files.get("document")
    if uploaded_file is None or uploaded_file.filename == "":
        return render_template(
            "quizzes/document_upload.html",
            error="Please select a document to upload.",
            upload_success=False
        ), 400
    

    safe_filename = secure_filename(uploaded_file.filename)

    try:

        source_text = extract_document_text(uploaded_file)
        quiz_data = generate_quiz(source_text,question_count)

    except ValueError as error:
        return render_template(
            "quizzes/document_upload.html",
            error=str(error),
            upload_success=False
        ),400
    except QuizGenerationError as error :
        return render_template("quizzes/document_upload.html", error = str(error), upload_success = False), 502



    document_type = uploaded_file.filename.rsplit(".", 1)[1].upper()

    quiz_session = create_quiz_session(current_user.id, quiz_data, safe_filename, document_type, question_count)  

    # - document_service.py supplies the extracted text.
    # - ai_service.py supplies the generated quiz dictionary.
    # - Flask-Login supplies the user's ID.
    # - quiz_service.py saves everything through QuizSession.


    return redirect (url_for("quizzes.quiz_attempt", quiz_id=quiz_session.id))

@quizzes.route("/attempt/<int:quiz_id>", methods = ['GET','POST'])
@login_required
def quiz_attempt(quiz_id):

    attempted_questions = get_attempt_questions(quiz_id, current_user.id)

    if attempted_questions is None:
        abort(404)

    if request.method == "POST":
        user_answers = [
            request.form.get(f"answer_{i}")
            for i in range(1, len(attempted_questions) + 1)
        ]

        completed_attempt = complete_quiz(quiz_id, current_user.id, user_answers)   

        if completed_attempt is None:
          abort(409)

        return render_template( "quizzes/result.html",attempt=completed_attempt )
    
    return render_template("quizzes/attempt.html", questions = attempted_questions, quiz_id = quiz_id)


@quizzes.route("/attempt/<int:quiz_id>/terminate", methods = ['POST'])
@login_required
def terminate_quiz(quiz_id):
    termination  = terminate_quiz_session(quiz_id, current_user.id)
    if termination is None:
        return jsonify({
            "success": False,
            "message": "Quiz session not found or is no longer active."
        }), 404

    return jsonify({
        "success": True,
        "message": "Quiz session terminated successfully."
    }), 200
    






# The workflow is:
# 1. Document uploaded
   
#    User uploads a PDF and selects 10 questions.
# 2. AI generates questions
   
#    generate_quiz() returns a dictionary containing 10 questions, options, correct answers and explanations.
# 3. Quiz session created
   
#    create_quiz_session() saves that generated quiz in the database.

# 4. Attempt page opens
#    The user is redirected to /attempt/15, for example.

# 5. Questions are retrieved
#    get_attempt_questions(15, current_user.id) retrieves the 10 questions and their options, without revealing correct answers.

# 6. HTML displays the question paper   
#    attempt.html displays all 10 questions, each with four selectable options.