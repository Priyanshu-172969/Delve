
from flask import Flask, render_template,request
from config import Config
from app.extensions import db,migrate,login_manager, csrf, limiter       #look how to import functions from different files in python
from werkzeug.middleware.proxy_fix import ProxyFix  

# HTTP transfers data without encryption, whereas HTTPS encrypts data during transmission.
# ProxyFix helps Flask correctly interpret trusted forwarded headers from Railway's reverse proxy.
# 1. A visitor opens DELVE using HTTPS.
# 2. Railway receives the HTTPS request.
# 3. Railway forwards it to your Flask server. The internal connection may use HTTP.
# 4. Flask sees HTTP and might mistakenly think the original visitor also used HTTP.
# 5. ProxyFix reads Railway's trusted X-Forwarded-Proto header and tells Flask that the original connection was HTTPS

def create_app(test_config = None):

    app = Flask(__name__)

    app.wsgi_app = ProxyFix( app.wsgi_app, x_for = 0, x_proto = 1)

    # - x_proto=1: Trust the protocol information supplied by one proxy, Railway's edge proxy.
    # - x_for=0: Don't trust forwarded client IP information because we aren't configuring that functionality right now.

    app.config.from_object(Config)

    if test_config is not None:
        app.config.update(test_config)

    db.init_app(app)
    csrf.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    limiter.init_app(app)

    login_manager.login_view = "auth.login"   #Tells Flask-Login which route should be used when an unauthenticated user tries to access a protected page.

    from app import models

    from app.main.routes import main
    from app.auth.routes import auth
    from app.quizzes.routes import quizzes
    
    app.register_blueprint(main)
    app.register_blueprint(auth, url_prefix = "/auth")
    app.register_blueprint(quizzes, url_prefix = "/quizzes")

    @app.errorhandler(429)
    def handle_rate_limit(error):

        response = error.get_response()

        if request.endpoint != "auth.login":
            return response

        response.set_data(
            render_template("errors/429.html")
        )

        response.content_type = "text/html; charset=utf-8"

        return response




    
    return app
