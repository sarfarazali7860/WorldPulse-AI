# Optional SQLite persistence module. The MVP currently uses Streamlit caching/session state.
import sqlite3
from pathlib import Path

def initialize_db(path="worldpulse.db"):
    conn = sqlite3.connect(path)
    conn.execute("""CREATE TABLE IF NOT EXISTS articles (
        url TEXT PRIMARY KEY, title TEXT, source TEXT, published_at TEXT, summary TEXT
    )""")
    conn.commit()
    conn.close()
