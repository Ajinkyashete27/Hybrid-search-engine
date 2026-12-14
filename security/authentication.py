from flask import request, session, redirect, url_for, flash, render_template
from werkzeug.security import check_password_hash
from database.database import query_db

def handle_login(request):
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = query_db("SELECT * FROM users WHERE username = ?", (username,), one=True)
        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash('Logged in successfully.', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'danger')
            
    return render_template('login.html')

def handle_logout():
    session.pop('user_id', None)
    session.pop('username', None)
    flash('Logged out successfully.', 'info')
    return redirect(url_for('login'))
