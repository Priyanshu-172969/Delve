from flask import Blueprint,render_template

quizzes = Blueprint("quizzes", __name__)

@quizzes.route("/create")
def create():
    return render_template("quizzes/create.html")
@quizzes.route("/history")
def history():
    return render_template("quizzes/history.html")