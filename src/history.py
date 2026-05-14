import sqlite3
import json
from datetime import datetime
import os

DB_PATH = "meeting_history.db"

def init_db():
    """Creates the database table if it doesn't exist."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS meetings
                 (id INTEGER PRIMARY KEY, filename TEXT, upload_date TEXT, transcript TEXT)''')
    conn.commit()
    conn.close()

def save_meeting(filename, transcript):
    """Saves a new meeting transcript to the database."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    # Check if file already exists to prevent duplicates on app refresh
    c.execute("SELECT id FROM meetings WHERE filename=?", (filename,))
    if not c.fetchone():
        date_str = datetime.now().strftime("%Y-%m-%d %H:%M")
        c.execute("INSERT INTO meetings (filename, upload_date, transcript) VALUES (?, ?, ?)",
                  (filename, date_str, transcript))
        conn.commit()
    conn.close()

def get_recent_meetings():
    """Fetches the history list for the sidebar."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, filename, upload_date FROM meetings ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()
    return rows

def get_meeting_text(meeting_id):
    """Retrieves the full transcript for a specific past meeting."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT transcript, filename FROM meetings WHERE id=?", (meeting_id,))
    row = c.fetchone()
    conn.close()
    if row:
        return row[0], row[1]
    return None, None