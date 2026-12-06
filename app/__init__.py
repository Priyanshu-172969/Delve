from flask import Flask 

def create_app():
    app = Flask(__name__)

    from app.main.routes import main
    from app.auth.routes import auth
    from app.quizzes.routes import quizzes


    app.register_blueprint(main)
    app.register_blueprint(auth, url_prefix = "/auth")
    app.register_blueprint(quizzes, url_prefix = "/quizzes")
    
    return app
