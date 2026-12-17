"""SQLite storage for saved articles and cached AI results. No keys or personal data."""
import json
import sqlite3
import time
from contextlib import closing


class Database:
    def __init__(self, path="worldpulse.db"):
        self.path = path
        with self._open() as conn, conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS saved (
                    owner TEXT NOT NULL, url TEXT NOT NULL, title TEXT NOT NULL, publisher TEXT,
                    published TEXT, saved_at REAL NOT NULL, article TEXT NOT NULL,
                    PRIMARY KEY (owner, url));
                CREATE TABLE IF NOT EXISTS analysis (
                    key TEXT PRIMARY KEY, url TEXT NOT NULL, kind TEXT NOT NULL,
                    result TEXT NOT NULL, created REAL NOT NULL);
            """)

    def _open(self):
        return closing(sqlite3.connect(self.path, timeout=10))

    def save_article(self, owner, article):
        with self._open() as conn, conn:
            conn.execute("INSERT OR IGNORE INTO saved VALUES (?,?,?,?,?,?,?)",
                         (owner, article["url"], article["title"], article.get("publisher"),
                          article.get("published"), time.time(), json.dumps(article)))

    def remove_article(self, owner, url):
        with self._open() as conn, conn:
            conn.execute("DELETE FROM saved WHERE owner=? AND url=?", (owner, url))

    def saved_articles(self, owner):
        with self._open() as conn:
            rows = conn.execute("SELECT article, saved_at FROM saved WHERE owner=? ORDER BY saved_at DESC",
                                (owner,)).fetchall()
        return [{**json.loads(a), "saved_at": t} for a, t in rows]

    def save_analysis(self, key, url, kind, result):
        with self._open() as conn, conn:
            conn.execute("INSERT OR REPLACE INTO analysis VALUES (?,?,?,?,?)",
                         (key, url, kind, json.dumps(result), time.time()))

    def get_analysis(self, key, max_age):
        with self._open() as conn:
            row = conn.execute("SELECT result, created FROM analysis WHERE key=?", (key,)).fetchone()
        return json.loads(row[0]) if row and time.time() - row[1] <= max_age else None

    def latest_analysis(self, url, kind):
        """Most recent stored result for an article (used on the Saved Articles page)."""
        with self._open() as conn:
            row = conn.execute("SELECT result FROM analysis WHERE url=? AND kind=? ORDER BY created DESC",
                               (url, kind)).fetchone()
        return json.loads(row[0]) if row else None
