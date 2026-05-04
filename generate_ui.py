import os

files = {
    "security-demo/static/style.css": """
:root { --bg: #1e1e1e; --text: #e0e0e0; --vuln: #ff4c4c; --sec: #4caf50; --panel: #2d2d2d; }
body { background: var(--bg); color: var(--text); font-family: monospace; margin: 0; padding: 20px; }
h1, h2, h3 { text-align: center; }
.disclaimer { background: #ffaa00; color: #000; padding: 10px; text-align: center; font-weight: bold; }
.nav { display: flex; justify-content: center; gap: 15px; margin: 20px 0; flex-wrap: wrap; }
.nav a { color: #fff; text-decoration: none; background: #333; padding: 10px 15px; border-radius: 5px; }
.nav a:hover { background: #555; }
.container { display: flex; gap: 20px; }
.panel { flex: 1; background: var(--panel); padding: 20px; border-radius: 8px; border-top: 5px solid #555; }
.panel.vulnerable { border-color: var(--vuln); }
.panel.secure { border-color: var(--sec); }
input, button { width: 100%; padding: 10px; margin: 10px 0; box-sizing: border-box; background: #444; color: #fff; border: 1px solid #666; }
button { cursor: pointer; font-weight: bold; }
.vulnerable button { background: var(--vuln); }
.secure button { background: var(--sec); }
.code-box { background: #000; padding: 10px; overflow-x: auto; font-size: 0.9em; }
.explanation { margin-top: 20px; font-size: 0.9em; color: #bbb; border-left: 3px solid #666; padding-left: 10px; }
""",
    "security-demo/templates/index.html": """
<!DOCTYPE html>
<html>
<head>
<link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
<title>Security Demo Dashboard</title>
</head>
<body>
<div class="disclaimer">EDUCATIONAL PURPOSES ONLY - DO NOT USE IN PRODUCTION</div>
<h1>Vulnerable vs Secure Web App Demo</h1>
<div class="nav">
    <a href="/sqli">SQL Injection</a>
    <a href="/xss">XSS</a>
    <a href="/auth">Broken Auth</a>
    <a href="/csrf">CSRF</a>
    <a href="/idor">IDOR</a>
</div>
<p style="text-align:center;">Select a module above to learn about different vulnerabilities.</p>
</body>
</html>
""",
    "security-demo/templates/sqli.html": """
<!DOCTYPE html>
<html>
<head>
<link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
<title>SQL Injection (SQLi)</title>
</head>
<body>
<div class="disclaimer">EDUCATIONAL PURPOSES ONLY</div>
<a href="/"><< Back</a>
<h2>Module 1: SQL Injection</h2>
<p><strong>Definition:</strong> Attacker executes malicious SQL queries to access or manipulate the database.</p>
<p><strong>Real-world:</strong> Data breaches exposing millions of passwords.</p>
<div class="container">
    <div class="panel vulnerable">
        <h3>🚨 VULNERABLE</h3>
        <form method="POST">
            <input type="hidden" name="mode" value="vulnerable">
            <input type="text" name="username" placeholder="Username (try: admin' OR '1'='1)" required>
            <input type="password" name="password" placeholder="Password">
            <button type="submit">Login</button>
        </form>
        <div class="code-box">query = f"SELECT * FROM users WHERE username='{username}'..."</div>
        <div class="explanation">Takes input directly into string. An attacker breaks out of the quotes.</div>
    </div>
    
    <div class="panel secure">
        <h3>✅ SECURE</h3>
        <form method="POST">
            <input type="hidden" name="mode" value="secure">
            <input type="text" name="username" placeholder="Username" required>
            <input type="password" name="password" placeholder="Password">
            <button type="submit">Login</button>
        </form>
        <div class="code-box">query = "SELECT * FROM users WHERE username=? AND password=?"<br>cur.execute(query, (user, pass))</div>
        <div class="explanation">Parameterized queries ensure input is treated strictly as data, not code.</div>
    </div>
</div>
{% if query %}
<div class="code-box" style="margin-top:20px;"><strong>Executed Query:</strong> {{ query }}</div>
{% endif %}
{% if results %}
<h4>Results (Logged In!):</h4>
<ul>{% for r in results %}<li>{{ r['username'] }} - {{ r['role'] }}</li>{% endfor %}</ul>
{% endif %}
</body>
</html>
"""
}

for path, content in files.items():
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content.strip())
