import os, sqlite3
from contextlib import closing

DB = "osint360.db"

def _connect():
    # closing() = the connection is ALWAYS closed, even if an error happens
    return closing(sqlite3.connect(DB, timeout=10))

def init_db():
    with _connect() as conn, conn:                 # "conn" as context = auto commit / rollback on error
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
        # extra columns for the charts. These names are FIXED in the code (never user input),
        # so building this one statement with an f-string is safe.
        for col, typ in [("profiles", "INTEGER DEFAULT 0"), ("breaches", "INTEGER DEFAULT 0"),
                         ("cracked", "INTEGER DEFAULT 0"), ("sites", "TEXT DEFAULT ''")]:
            try:
                conn.execute(f"ALTER TABLE assessments ADD COLUMN {col} {typ}")
            except sqlite3.OperationalError:
                pass   # column already exists
    try:
        os.chmod(DB, 0o600)                        # only the owner can read/write the database file
    except OSError:
        pass

# saves one report (never a password).
# The "?" placeholders send values separately from the SQL -> SQL injection is impossible.
def save_assessment(username, email, risk_level, risk_score,
                    profiles=0, breaches=0, cracked=False, sites=""):
    with _connect() as conn, conn:
        conn.execute(
            "INSERT INTO assessments (username, email, risk_level, risk_score, "
            "profiles, breaches, cracked, sites) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (str(username)[:40], str(email)[:254], str(risk_level)[:10], int(risk_score),
             int(profiles), int(breaches), int(bool(cracked)), str(sites)[:5000])
        )

# newest first. Columns: 0 id, 1 username, 2 email, 3 level, 4 score,
# 5 date, 6 profiles, 7 breaches, 8 cracked, 9 sites
def load_history():
    with _connect() as conn:
        return conn.execute(
            "SELECT id, username, email, risk_level, risk_score, created_at, "
            "profiles, breaches, cracked, sites FROM assessments ORDER BY id DESC"
        ).fetchall()
