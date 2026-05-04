from flask import Flask, render_template, request, g, session, redirect, url_for, make_response
import sqlite3
import os
import bcrypt

app = Flask(__name__)
app.secret_key = 'super_secret_demo_key'  # Insecure key for demo purposes

# Detect if running on Vercel to use the writable /tmp directory
if os.environ.get('VERCEL') == '1':
    import tempfile
    DATABASE = os.path.join(tempfile.gettempdir(), 'demo.db')
else:
    DATABASE = 'demo.db'

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

@app.route('/')
def index():
    return render_template('index.html')

# 1. SQL Injection
@app.route('/sqli', methods=['GET', 'POST'])
def sqli():
    query = ""
    results = []
    error = None
    mode = request.form.get('mode', 'vulnerable')
    
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')
        db = get_db()
        cur = db.cursor()
        
        if mode == 'vulnerable':
            # VULNERABLE: Direct string concatenation
            query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
            try:
                cur.execute(query) 
                results = cur.fetchall()
            except Exception as e:
                error = str(e)
        else:
            # SECURE: Parameterized queries
            query = "SELECT * FROM users WHERE username=? AND password=?"
            cur.execute(query, (username, password))
            results = cur.fetchall()
            
    return render_template('sqli.html', query=query, results=results, error=error)

# Add routes for XSS, Auth, CSRF, and IDOR below similarly...
import secrets

# Generates CSRF tokens for Secure validation
@app.context_processor
def inject_csrf_token():
    def csrf_token():
        if 'csrf_token' not in session:
            session['csrf_token'] = secrets.token_hex(16)
        return session['csrf_token']
    return dict(csrf_token=csrf_token)

# Simple dictionary for Auth rate limiting demo
login_attempts = {}

# 2. Cross-Site Scripting (XSS)
@app.route('/xss', methods=['GET', 'POST'])
def xss():
    mode = request.form.get('mode', request.args.get('mode', 'vulnerable'))
    db = get_db()
    cur = db.cursor()
    
    if request.method == 'POST':
        comment = request.form.get('comment', '')
        cur.execute("INSERT INTO comments (content) VALUES (?)", (comment,))
        db.commit()
    
    cur.execute("SELECT * FROM comments ORDER BY id DESC")
    comments = cur.fetchall()
    
    return render_template('xss.html', comments=comments, mode=mode)

# 3. Broken Authentication
@app.route('/auth', methods=['GET', 'POST'])
def auth():
    message = None
    mode = request.form.get('mode', 'vulnerable')
    
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')
        
        if mode == 'vulnerable':
            db = get_db()
            cur = db.cursor()
            cur.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
            user = cur.fetchone()
            if user:
                session['user'] = username # Weak session token
                message = f"Logged in successfully as {username} (VULNERABLE)"
            else:
                message = "Invalid credentials"
                
        else:
            ip = request.remote_addr
            attempts = login_attempts.get(ip, 0)
            if attempts >= 3:
                message = "Account locked due to too many failed attempts."
                return render_template('auth.html', message=message)
                
            db = get_db()
            cur = db.cursor()
            cur.execute("SELECT * FROM users WHERE username=?", (username,))
            user = cur.fetchone()
            
            valid_pass = False
            if user:
                # Simulating checking hashed password 
                if password == user['password']:
                    valid_pass = True
                    
            if valid_pass:
                login_attempts[ip] = 0
                session.clear() 
                session['user_id'] = user['id']
                message = f"Logged in successfully securely!"
            else:
                login_attempts[ip] = attempts + 1
                message = "Invalid credentials"

    return render_template('auth.html', message=message)

# 4. Cross-Site Request Forgery (CSRF)
@app.route('/csrf', methods=['GET', 'POST'])
def csrf():
    message = None
    mode = request.form.get('mode', 'vulnerable')
    
    if request.method == 'POST':
        email = request.form.get('email', '')
        
        if mode == 'vulnerable':
            message = f"Email updated to {email} successfully! (No CSRF check)"
        else:
            token = request.form.get('csrf_token')
            if not token or token != session.get('csrf_token'):
                message = "HTTP 403 Forbidden: CSRF Token missing or incorrect! Request Blocked."
            else:
                message = f"Email updated to {email} securely!"

    return render_template('csrf.html', message=message)

# 5. Insecure Direct Object References (IDOR)
@app.route('/idor', methods=['GET'])
def idor():
    mode = request.args.get('mode', 'vulnerable')
    user_id = request.args.get('user_id', '1')
    message = None
    user_data = None
    
    db = get_db()
    cur = db.cursor()
    cur.execute("SELECT * FROM users WHERE id=?", (user_id,))
    target_user = cur.fetchone()
    
    current_user_id = 1 # Simulating logged-in user admin
    
    if mode == 'vulnerable':
        if target_user:
            user_data = target_user['username']
            message = "Profile loaded based solely on URL parameter."
        else:
            message = "User not found."
            
    else:
        if str(current_user_id) != str(user_id) and target_user:
             message = "HTTP 403 Forbidden: You do not have permission to view this profile."
        elif target_user:
             user_data = target_user['username']
             message = "Profile loaded securely. Authorization matched."
        else:
             message = "User not found."

    return render_template('idor.html', data=user_data, message=message, mode=mode)

if __name__ == '__main__':
    # Initialize DB on first run
    from database import init_db
    if not os.path.exists(DATABASE):
        init_db(DATABASE)
    app.run(debug=True, port=5000)

# Also ensure DB exists when running in Vercel's serverless environment
if os.environ.get('VERCEL') == '1':
    from database import init_db
    if not os.path.exists(DATABASE):
        init_db(DATABASE)
