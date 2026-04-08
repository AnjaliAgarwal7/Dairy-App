from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'your_secret_key'

# ---------- DATABASE SETUP ----------
def init_db():
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()

    # Users table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        theme_name TEXT
    )
    ''')

    # Journal entries table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS entries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        title TEXT,
        content TEXT,
        date TEXT
    )
    ''')

    conn.commit()
    conn.close()

# ---------- ROUTES ----------
@app.route('/')
def home():
    if 'username' in session:
        return redirect(url_for('dashboard'))
    return render_template('home.html')

# ---------- SIGNUP ----------
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        hashed_password = generate_password_hash(password)  # Hash the password

        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO users (username, password, theme_name) VALUES (?, ?, ?)",
                (username, hashed_password, 'default')
            )
            conn.commit()

            session['username'] = username
            session['theme_name'] = 'default'
            return redirect(url_for('theme'))

        except sqlite3.IntegrityError:
            return "⚠️ Username already exists! Please try another one."
        finally:
            conn.close()

    return render_template('signup.html')

# ---------- LOGIN ----------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user[2], password):  # Verify hashed password
            session['username'] = username
            session['theme_name'] = user[3] if user[3] else 'default'
            return redirect(url_for('dashboard'))
        else:
            return "❌ Invalid username or password!"

    return render_template('login.html')

# ---------- THEME SELECTION ----------
@app.route('/theme', methods=['GET', 'POST'])
def theme():
    if 'username' not in session:
        return redirect(url_for('login'))

    username = session['username']

    if request.method == 'POST':
        selected_theme = request.form['theme']

        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE users SET theme_name = ? WHERE username = ?",
            (selected_theme, username)
        )
        conn.commit()
        conn.close()

        session['theme_name'] = selected_theme
        return redirect(url_for('dashboard'))

    # For GET request — fetch current theme
    theme = session.get('theme_name', 'default')
    return render_template('theme.html', theme=theme)

# ---------- DASHBOARD ----------
@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))

    username = session['username']
    theme = session.get('theme_name', 'default')  # <--- here

    # Count entries for this user
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM entries WHERE username = ?", (username,))
    entry_count = cursor.fetchone()[0]
    conn.close()

    return render_template('dashboard.html', username=username, theme=theme, entry_count=entry_count)

# ---------- ADD ENTRY ----------
from datetime import datetime

@app.route('/add_entry', methods=['GET', 'POST'])
def add_entry():
    if 'username' not in session:
        return redirect(url_for('login'))

    username = session['username']
    theme = session.get('theme_name', 'default')  # ← get theme from session

    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")  # store date

        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO entries (username, title, content, date) VALUES (?, ?, ?, ?)",
            (username, title, content, date)
        )
        conn.commit()
        conn.close()

        return redirect(url_for('view_entries'))

    # GET request → send theme and current date
    return render_template(
        'add_entry.html',
        username=username,
        theme=theme,
        date=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )


# ---------- VIEW ENTRIES ----------
@app.route('/view_entries')
def view_entries():
    if 'username' not in session:
        return redirect(url_for('login'))

    username = session['username']
    theme = session.get('theme_name', 'default')  # <--- here

    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute("SELECT title, content, date FROM entries WHERE username = ? ORDER BY id DESC", (username,))
    entries = cursor.fetchall()
    conn.close()

    return render_template('view_entries.html', entries=entries, username=username, theme=theme)

# ---------- LOGOUT ----------
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

# ---------- MAIN ----------
if __name__ == '__main__':
    init_db()
    app.run(debug=True)
