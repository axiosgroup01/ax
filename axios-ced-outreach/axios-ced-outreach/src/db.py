import sqlite3, datetime as dt

DB = "leads.db"
SCHEMA = """
CREATE TABLE IF NOT EXISTS leads(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  place_id TEXT UNIQUE, name TEXT, website TEXT, email TEXT, phone TEXT, address TEXT,
  query TEXT,
  status TEXT DEFAULT 'new',   -- new | no_email | exported
  created TEXT, exported_at TEXT
);
"""

def conn():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    c.executescript(SCHEMA)
    return c

def now():
    return dt.datetime.utcnow().isoformat(timespec="seconds")
