from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from flask import session, redirect, url_for, flash
from database.database import query_db, execute_db

def init_admin():
    """Create a default admin user if one doesn't exist."""
    admin = query_db("SELECT * FROM users WHERE username = 'admin'", one=True)
    if not admin:
        hashed_pw = generate_password_hash('admin123')
        execute_db("INSERT INTO users (username, password_hash) VALUES (?, ?)", ('admin', hashed_pw))
        print("Default admin created: admin / admin123")

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function
