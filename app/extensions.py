import os
from flask import request
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from flask_limiter import Limiter


db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
csrf = CSRFProtect()


def get_client_ip():
    client_ip = request.headers.get("X-Real-IP") or request.remote_addr
    #request.headers.get("X-Real-IP"): Retrieves the visitor's IP supplied by Railway.
    #request.remote_addr: Provides a fallback, particularly useful when testing locally.
    return client_ip


limiter = Limiter( key_func = get_client_ip, storage_uri= os.getenv("RATELIMIT_STORAGE_URI","memory://"))   #get_client_ip = Passing a function(not calling) : "Whenever you need to identify the visitor, call this function."


# 1. key_func = get_client_ip
# Tells Flask-Limiter which visitor it should associate a request with. We're using the IP-identification function you just created.

# 2. storage_uri = "memory://"
# Tells Flask-Limiter to store its counters in application memory for now.

# This is suitable for testing, but remember that counters won't be shared across multiple workers and will disappear when the process restarts. We'll need shared storage such as Redis for reliable production rate limiting.