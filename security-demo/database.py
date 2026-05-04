import sqlite3

def init_db(db_path='demo.db'):
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    
    # Users table
    c.execute('''CREATE TABLE IF NOT EXISTS users (
                 id INTEGER PRIMARY KEY,
                 username TEXT,
                 password TEXT,
                 role TEXT)''')
                 
    # Comments table (for XSS)
    c.execute('''CREATE TABLE IF NOT EXISTS comments (
                 id INTEGER PRIMARY KEY,
                 content TEXT)''')
                 
    # Insert dummy data
    c.execute("DELETE FROM users")
    c.execute("INSERT INTO users (username, password, role) VALUES ('admin', 'supersecret123', 'admin')")
    c.execute("INSERT INTO users (username, password, role) VALUES ('user', 'password123', 'user')")
    
    c.execute("DELETE FROM comments")
    c.execute("INSERT INTO comments (content) VALUES ('First comment!')")
    
    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()
    print("Database initialized.")