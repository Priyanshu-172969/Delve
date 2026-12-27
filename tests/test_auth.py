# Verifies that a registered user can log in with valid credentials.
# HTTP 302 indicates that the application redirects after successful login.
# Tests whether registration creates a user and securely hashes their password.

from app.models import User
from app.extensions import db


def test_register_creates_user(client):

    response = client.post("/auth/register", 
        data={
        "username": "testuser",
        "email": "test@example.com",
        "password": "StrongPass123!",
        "confirm_password": "StrongPass123!"
      }
    )

    assert response.status_code == 302

    user = User.query.filter_by(email="test@example.com").first()

    assert user is not None
    assert user.check_password("StrongPass123!")
    assert user.password_hash != "StrongPass123!"



def test_login_with_correct_password(client):

    user = User(username="loginuser", email="login@example.com")
    user.set_password("StrongPass123!")

    db.session.add(user)
    db.session.commit()

    response = client.post("/auth/login", 
        data={
        "email": "login@example.com",
        "password": "StrongPass123!"
    })

    assert response.status_code == 302



# Verifies that incorrect login credentials are rejected
# and the application displays a generic error message.

def test_login_wrong_password(client):

    user = User(username = "wrongpass", email = "wrong@example.com")    
    user.set_password("CorrectPass123!")

    db.session.add(user)
    db.session.commit()

    response = client.post("/auth/login",
         data = {
            "email" : "wrong@example.com",
            "password" : "IncorrectPass123!"
         }

    )

    assert response.status_code == 200
    assert b"Invalid email or password" in response.data



def test_login_wrong_email(client):
    user = User(username = "wrongpass", email = "wrong@example.com") 
    user.set_password("CorrectPassword123!")

    db.session.add(user)
    db.session.commit()

    response = client.post("/auth/login",
        data = {
          "email" : "unregistered@example.com",
          "password" : "CorrectPassword123!"
        }                                       
    )   

    assert response.status_code == 200
    assert b"Invalid email or password" in response.data


# Verifies that registration rejects mismatched passwords.

def test_register_password_mismatch(client):

    response = client.post("/auth/register",
        data={
        "username": "mismatchuser",
        "email": "mismatch@example.com",
        "password": "StrongPass123!",
        "confirm_password": "DifferentPass123!"
        }
    )

    assert response.status_code == 200
    assert b"Passwords do not match." in response.data

    user = User.query.filter_by(email="mismatch@example.com").first()

    assert user is None




# Verifies that DELVE prevents registration with an already registered email.
def test_register_existing_email(client):

    user = User(username = "existinguser", email = "existing@example.com")
    user.set_password("StrongPassword123!")

    db.session.add(user)
    db.session.commit()

    response = client.post("/auth/register",
        data = {
          "username" : "newuser",
          "email" : "existing@example.com",
          "password" : "AnotherPassword123!",
          "confirm_password" : "AnotherPassword123!"
        }
    )    

    assert response.status_code == 200

    assert b"Email already exists" in response.data

    assert User.query.count() == 1



# Verifies that DELVE prevents registration with an already registered username.
def test_register_existing_username(client):

    user = User(username = "existinguser", email = "existing@example.com")
    user.set_password("StrongPassword123!")

    db.session.add(user)
    db.session.commit()

    response = client.post("/auth/register",
        data = {
          "username" : "existinguser",
          "email" : "new@example.com",
          "password" : "AnotherPassword123!",
          "confirm_password" : "AnotherPassword123!"
         }
    )    

    assert response.status_code == 200    #reload the same page
    assert b"Username already exists" in response.data
    assert User.query.count() == 1




# Verifies that an authenticated user can successfully log out.

def test_logout(client):

    user = User(username="logoutuser", email="logout@example.com")
    user.set_password("StrongPass123!")

    db.session.add(user)
    db.session.commit()

    # Authenticate the user before requesting logout.
    client.post("/auth/login", 
        data={
        "email": "logout@example.com",
        "password": "StrongPass123!"
        }
    )

    response = client.post("/auth/logout")

    assert response.status_code == 302  #It tells the browser that the requested page is available at another URL and it should redirect there.
    assert response.location.endswith("/auth/login")