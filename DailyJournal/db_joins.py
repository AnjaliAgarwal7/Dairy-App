import sqlite3

DB_NAME = 'users.db'

# INNER JOIN: get entries for a specific user
def get_user_entries(username):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT e.title, e.content, e.date, u.theme_name
        FROM entries e
        JOIN users u ON e.username = u.username
        WHERE e.username = ?
        ORDER BY e.date DESC
    ''', (username,))
    entries = cursor.fetchall()
    conn.close()
    return entries

# LEFT JOIN: get total entries per user, including zero entries
def get_entries_count_per_user():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT u.username, COUNT(e.id) AS total_entries
        FROM users u
        LEFT JOIN entries e ON u.username = e.username
        GROUP BY u.username
        ORDER BY total_entries DESC
    ''')
    results = cursor.fetchall()
    conn.close()
    return results

# Optional: INNER JOIN version for counts (only users with entries)
def get_entries_count_only_with_entries():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT u.username, COUNT(e.id) AS total_entries
        FROM users u
        JOIN entries e ON u.username = e.username
        GROUP BY u.username
        ORDER BY total_entries DESC
    ''')
    results = cursor.fetchall()
    conn.close()
    return results
