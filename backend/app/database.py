import sqlite3
from pathlib import Path

# --- Database Setup ---
DB_PATH = Path(__file__).parent.parent / "meetings.db"
CONN = sqlite3.connect(DB_PATH, check_same_thread=False)
CURSOR = CONN.cursor()

def setup_database():
    """Creates the necessary tables for the agent's memory."""
    CURSOR.execute('''
        CREATE TABLE IF NOT EXISTS meetings (
            event_id TEXT PRIMARY KEY,
            title TEXT,
            start_time TEXT,
            reminders_sent INTEGER DEFAULT 0
        )
    ''')
    CURSOR.execute('''
        CREATE TABLE IF NOT EXISTS attendees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_id TEXT,
            email TEXT,
            status TEXT DEFAULT 'needsAction',
            FOREIGN KEY (event_id) REFERENCES meetings (event_id)
        )
    ''')
    CONN.commit()

def is_new_event(event_id):
    CURSOR.execute("SELECT 1 FROM meetings WHERE event_id = ?", (event_id,))
    return CURSOR.fetchone() is None

def add_meeting_to_monitor(event):
    event_id = event['id']
    title = event.get('summary', 'No Title')
    start_time = event['start'].get('dateTime')
    CURSOR.execute("INSERT INTO meetings (event_id, title, start_time) VALUES (?, ?, ?)", (event_id, title, start_time))
    for attendee in event.get('attendees', []):
        if not attendee.get('organizer', False):
            CURSOR.execute("INSERT INTO attendees (event_id, email) VALUES (?, ?)", (event_id, attendee['email']))
    CONN.commit()
    print(f"AGENT MEMORY: Now monitoring meeting '{title}'.")

def update_attendee_status(event_id, email, status):
    CURSOR.execute("UPDATE attendees SET status = ? WHERE event_id = ? AND email = ?", (status, event_id, email))
    CONN.commit()
    print(f"AGENT MEMORY: Updated status for {email} to '{status}'.")

def get_pending_and_declined_attendees(event_id):
    """Gets attendees who haven't responded or have declined."""
    CURSOR.execute("SELECT email FROM attendees WHERE event_id = ? AND (status = 'needsAction' OR status = 'declined')", (event_id,))
    return [row[0] for row in CURSOR.fetchall()]

def mark_reminders_as_sent(event_id):
    CURSOR.execute("UPDATE meetings SET reminders_sent = 1 WHERE event_id = ?", (event_id,))
    CONN.commit()

setup_database()

