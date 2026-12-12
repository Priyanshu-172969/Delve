from flask import Blueprint,render_template,request
from flask_login import login_required
from app.services.document_service import extract_document_text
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




@quizzes.route("/document-upload", methods=["GET", "POST"])
@login_required
def document_upload():

    if request.method == "GET":
        return render_template(
            "quizzes/document_upload.html",
            error=None,
            upload_success=False
        )

    uploaded_file = request.files.get("document")

    if uploaded_file is None or uploaded_file.filename == "":
        return render_template(
            "quizzes/document_upload.html",
            error="Please select a document to upload.",
            upload_success=False
        ), 400

    try:
        extract_document_text(uploaded_file)

    except ValueError as error:
        return render_template(
            "quizzes/document_upload.html",
            error=str(error),
            upload_success=False
        ), 400

    document_type = uploaded_file.filename.rsplit(".", 1)[1].upper()

    return render_template(
        "quizzes/document_upload.html",
        error=None,
        upload_success=True,
        document_name=uploaded_file.filename,
        document_type=document_type
    )
