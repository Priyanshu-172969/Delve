#The biggest reason for automated testing is not to prove that your website works today. It is to help ensure that tomorrow's code changes don't break today's working features.

import pytest
from app import create_app
from app.extensions import db

@pytest.fixture(autouse=True)

def app():


    test_app = create_app({
        "TESTING" : True,
        "SQLALCHEMY_DATABASE_URI" : "sqlite:///:memory:",
        "SECRET_KEY" : "test_secret_key",
        "WTF_CSRF_ENABLED" : False,
        "RATELIMIT_ENABLED" : False

    })

    # Safety check: tests must never connect to MySQL.
    assert test_app.config["SQLALCHEMY_DATABASE_URI"].startswith("sqlite:")

    with test_app.app_context():
        db.create_all()       #	Creates database tables
        yield test_app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


    
#1. @pytest.fixture()
# A fixture is a reusable setup function. Pytest prepares it when a test requests it.


# 2. yield
# This divides the fixture into two stages:
# - Before yield: prepare the application and database.
# - After yield: clean up the database.


# 3. app.test_client()
# This gives us a simulated browser. We can send GET and POST requests and inspect the responses programmatically.