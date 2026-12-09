from flask import Blueprint,render_template
from flask_login import login_required
quizzes = Blueprint("quizzes", __name__)

@quizzes.route("/create")
@login_required
def create():
    return render_template("quizzes/create.html")
@quizzes.route("/history")
@login_required
def history():
    return render_template("quizzes/history.html")