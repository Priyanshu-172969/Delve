from flask import Flask
from config import Config
from app.extensions import db,migrate  #look how to import functions from different files in python


def create_app():
    app = Flask(__name__)

    app.config.from_object(Config)
    db.init_app(app)
    migrate.init_app(app, db)
    from app import models

    from app.main.routes import main
    from app.auth.routes import auth
    from app.quizzes.routes import quizzes
    app.register_blueprint(main)
    app.register_blueprint(auth, url_prefix = "/auth")
    app.register_blueprint(quizzes, url_prefix = "/quizzes")

    
    return app
