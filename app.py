from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import os
from datetime import timedelta

app = Flask(__name__)
app.secret_key = 'phoenix_edge_secret_key_2024'
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=2)

# Simple user database (in production, use a proper database)
USERS = {
    'admin@phoenixedge.com': {'password': 'admin123', 'role': 'admin', 'name': 'Admin User'},
    'user@phoenixedge.com': {'password': 'user123', 'role': 'user', 'name': 'Regular User'}
}

# Store registered users (in memory - use database in production)
REGISTERED_USERS = {}

@app.route('/')
def index():
    """Opening animation page"""
    return render_template('opening.html')

@app.route('/login')
def login_page():
    """Login page"""
    return render_template('login.html')

@app.route('/authenticate', methods=['POST'])
def authenticate():
    """Handle login authentication"""
    email = request.form.get('email')
    password = request.form.get('password')
    
    # Check default users
    if email in USERS and USERS[email]['password'] == password:
        session['logged_in'] = True
        session['email'] = email
        session['role'] = USERS[email]['role']
        session['name'] = USERS[email]['name']
        session.permanent = True
        return jsonify({'success': True, 'role': USERS[email]['role']})
    
    # Check registered users
    if email in REGISTERED_USERS and REGISTERED_USERS[email]['password'] == password:
        session['logged_in'] = True
        session['email'] = email
        session['role'] = REGISTERED_USERS[email]['role']
        session['name'] = REGISTERED_USERS[email]['name']
        session.permanent = True
        return jsonify({'success': True, 'role': REGISTERED_USERS[email]['role']})
    
    return jsonify({'success': False, 'message': 'Invalid credentials'})

@app.route('/register', methods=['POST'])
def register():
    """Handle user registration"""
    data = request.get_json()
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    
    # Check if user already exists
    if email in USERS or email in REGISTERED_USERS:
        return jsonify({'success': False, 'message': 'User already exists'})
    
    # Register new user with 'user' role by default
    REGISTERED_USERS[email] = {
        'password': password,
        'role': 'user',
        'name': name
    }
    
    return jsonify({'success': True, 'message': 'Registration successful'})

@app.route('/dashboard')
def dashboard():
    """Main dashboard - checks user role"""
    if 'logged_in' not in session:
        return redirect(url_for('login_page'))
    
    role = session.get('role', 'user')
    name = session.get('name', 'User')
    
    return render_template('dashboard.html', role=role, name=name)

@app.route('/inventory')
def inventory():
    """Inventory management page"""
    if 'logged_in' not in session:
        return redirect(url_for('login_page'))
    
    return render_template('inventory.html')

@app.route('/logout')
def logout():
    """Logout user"""
    session.clear()
    return redirect(url_for('login_page'))

if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    
    app.run(debug=True, port=5000)