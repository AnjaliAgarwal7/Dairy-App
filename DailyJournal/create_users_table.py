import sqlite3

# Connect to the same users.db file
conn = sqlite3.connect('users.db')
cursor = conn.cursor()

# Drop old table (to start clean)
cursor.execute('DROP TABLE IF EXISTS users;')

# Create new users table with theme tracking
cursor.execute('''
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    theme_name TEXT
)
''')

conn.commit()
conn.close()

print("✅ Users table recreated successfully.")
