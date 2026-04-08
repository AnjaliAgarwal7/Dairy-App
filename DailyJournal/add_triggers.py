import sqlite3

DB_NAME = 'users.db'

def add_triggers():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # 1️⃣ Add last_modified column if not exists
    cursor.execute("PRAGMA table_info(entries);")
    columns = [col[1] for col in cursor.fetchall()]
    if 'last_modified' not in columns:
        cursor.execute("ALTER TABLE entries ADD COLUMN last_modified TEXT;")
        print("✅ Added last_modified column to entries table")

    # 2️⃣ Trigger: Update last_modified after entry update
    cursor.execute('''
    CREATE TRIGGER IF NOT EXISTS update_last_modified
    AFTER UPDATE ON entries
    FOR EACH ROW
    BEGIN
        UPDATE entries
        SET last_modified = CURRENT_TIMESTAMP
        WHERE id = OLD.id;
    END;
    ''')
    print("✅ Created trigger: update_last_modified")

    # 3️⃣ Trigger: Prevent duplicate titles per user
    cursor.execute('''
    CREATE TRIGGER IF NOT EXISTS prevent_duplicate_titles
    BEFORE INSERT ON entries
    FOR EACH ROW
    BEGIN
        SELECT
        CASE
            WHEN EXISTS (
                SELECT 1 FROM entries
                WHERE username = NEW.username AND title = NEW.title
            )
            THEN
                RAISE(ABORT, 'Duplicate title for this user!')
        END;
    END;
    ''')
    print("✅ Created trigger: prevent_duplicate_titles")

    # 4️⃣ Trigger: Log deletions
    # Create deletions_log table if not exists
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS deletions_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        entry_id INTEGER,
        deleted_at TEXT
    );
    ''')
    print("✅ Created table: deletions_log")

    cursor.execute('''
    CREATE TRIGGER IF NOT EXISTS log_deletion
    AFTER DELETE ON entries
    FOR EACH ROW
    BEGIN
        INSERT INTO deletions_log (username, entry_id, deleted_at)
        VALUES (OLD.username, OLD.id, CURRENT_TIMESTAMP);
    END;
    ''')
    print("✅ Created trigger: log_deletion")

    conn.commit()
    conn.close()
    print("✅ All triggers added successfully!")

if __name__ == "__main__":
    add_triggers()
