import sqlite3

DB = "osint360.db"

def init_db():
    conn = sqlite3.connect(DB)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS assessments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            email TEXT,
            risk_level TEXT,
            risk_score INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    # extra columns for the charts (added safely to an old database)
    for col, typ in [("profiles", "INTEGER DEFAULT 0"), ("breaches", "INTEGER DEFAULT 0"),
                     ("cracked", "INTEGER DEFAULT 0"), ("sites", "TEXT DEFAULT ''")]:
        try:
            conn.execute(f"ALTER TABLE assessments ADD COLUMN {col} {typ}")
        except sqlite3.OperationalError:
            pass   # column already exists
    conn.commit()
    conn.close()

# saves one report (never a password)
def save_assessment(username, email, risk_level, risk_score,
                    profiles=0, breaches=0, cracked=False, sites=""):
    conn = sqlite3.connect(DB)
    conn.execute(
        "INSERT INTO assessments (username, email, risk_level, risk_score, "
        "profiles, breaches, cracked, sites) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (username, email, risk_level, risk_score, profiles, breaches, int(cracked), sites)
    )
    conn.commit()
    conn.close()

# newest first. Columns: 0 id, 1 username, 2 email, 3 level, 4 score,
# 5 date, 6 profiles, 7 breaches, 8 cracked, 9 sites
def load_history():
    conn = sqlite3.connect(DB)
    rows = conn.execute(
        "SELECT id, username, email, risk_level, risk_score, created_at, "
        "profiles, breaches, cracked, sites FROM assessments ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return rows