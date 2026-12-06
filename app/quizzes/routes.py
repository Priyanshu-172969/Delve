from flask import Blueprint

quizzes = Blueprint("quizzes", __name__)

@quizzes.route("/create")
def create():
    return "Create a new quiz"
@quizzes.route("/history")
def history():
    return "View quiz history"