from flask import Blueprint,render_template,request,redirect,url_for,flash
from app.extensions import db, limiter
from flask_login import login_user, logout_user, login_required
from app.models import User

auth = Blueprint("auth", __name__)

@auth.route("/login", methods = ['GET','POST'])
@limiter.limit("5 per minute", methods = ['POST'])
def login():

    if request.method == "POST":
        email = request.form.get("email","").strip()
        password = request.form.get("password","")

        if not email or not password :
            return render_template("auth/login.html", error = "Please enter both email and Password", email = email)
        
        user = User.query.filter_by(email=email).first()

        if user is None:
            return render_template(
                    "auth/login.html",
                    error="Invalid email or password.", # Dont let hackers discover which email addresses have registered accounts on DELVE
                    email=email
            )
        
        if not user.check_password(password):
            return render_template(
                "auth/login.html",
                error="Invalid email or password.",
                email=email
            )
        
        login_user(user)
        return redirect(url_for("main.dashboard"))
    
    return render_template("auth/login.html")


@auth.route("/register", methods = ['GET','POST'])
def register():

    if request.method == "POST" :
        username = request.form.get("username","").strip()
        email = request.form.get("email","").strip()
        password = request.form.get("password","")
        confirm_password = request.form.get("confirm_password","")

        if not username or not email or not password or not confirm_password:
            return render_template("auth/register.html", error = "All fields are required.", username=username, email=email)
        if User.query.filter_by(username=username).first():
            return render_template("auth/register.html", error = "Username already exists.", username=username, email=email)
        if User.query.filter_by(email=email).first():
            return render_template("auth/register.html", error = "Email already exists.", username=username, email=email)
        if password != confirm_password:
            return render_template("auth/register.html", error = "Passwords do not match.", username=username, email=email)

        new_user = User(
            username=username,
            email=email
        )

        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()


        flash("Registration successful! Please log in.", "success")         
        return redirect(url_for("auth.login"))
    
    return render_template("auth/register.html")


@auth.route("/logout", methods = ["POST"])
@login_required
def logout():
    logout_user() 
    flash("Successfully Logged out!", "success")
    return redirect(url_for("auth.login"))
            


       



