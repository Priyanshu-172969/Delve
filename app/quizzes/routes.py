from flask import Blueprint,render_template,request
from flask_login import login_required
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
            success = "Quiz Configuration accepted! Ready to generate your quiz" 
        
    return render_template("quizzes/create.html",categories=QUIZ_CATEGORIES, question_counts=QUESTION_COUNTS, selected_category = selected_category
    ,selected_count = selected_count,error = error,success = success)


@quizzes.route("/history")
@login_required
def history():
    return render_template("quizzes/history.html")

