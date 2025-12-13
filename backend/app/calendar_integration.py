import os
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from datetime import datetime, timezone, timedelta

# --- Google API Setup ---
TOKEN_PATH = os.environ.get("GOOGLE_TOKEN_PATH", "credentials/token.json")
# This now includes all permissions needed for reading and writing events.
SCOPES = [
    'https://www.googleapis.com/auth/calendar.events', 
    'https://www.googleapis.com/auth/calendar.readonly'
]

def load_credentials():
    """Loads Google credentials from the token file."""
    if not os.path.exists(TOKEN_PATH):
        print("!!! Google Auth Error: Token file not found. Please run oauth_create_token.py first. !!!")
        return None
    return Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)

def get_upcoming_events():
    """Fetches upcoming events from the user's primary calendar for the next 7 days."""
    creds = load_credentials()
    if not creds: return []
    try:
        service = build('calendar', 'v3', credentials=creds)
        now = datetime.now(timezone.utc).isoformat()
        events_result = service.events().list(
            calendarId='primary', 
            timeMin=now,
            maxResults=10, 
            singleEvents=True,
            orderBy='startTime'
        ).execute()
        return events_result.get('items', [])
    except Exception as e:
        print(f"!!! Google API Error (Read): Failed to fetch calendar events: {e} !!!")
        return []

def get_event_rsvps(event_id):
    """Gets the latest RSVP status for all attendees of a specific event."""
    creds = load_credentials()
    if not creds: return []
    try:
        service = build('calendar', 'v3', credentials=creds)
        event = service.events().get(calendarId='primary', eventId=event_id).execute()
        return event.get('attendees', [])
    except Exception as e:
        print(f"!!! Google API Error (Read): Failed to fetch RSVP status for event {event_id}: {e} !!!")
        return []

# --- THIS IS THE MISSING FUNCTION ---
def create_calendar_event_if_needed(analysis_result):
    """
    Creates Google Calendar events based on the deadlines extracted by the LLM.
    This is the "tool" that was missing.
    """
    creds = load_credentials()
    if not creds: return []
        
    service = build('calendar', 'v3', credentials=creds)
    events_created = []
    deadlines = analysis_result.get("deadlines", [])

    for d in deadlines:
        iso_str = d.get("deadline_iso")
        task_summary = d.get("task") or "Meeting Task"
        
        if iso_str:
            try:
                start_dt = datetime.fromisoformat(iso_str)
                # Assume a 1-hour duration for any task found in the summary
                end_dt = start_dt + timedelta(hours=1)
                
                event_body = {
                    'summary': task_summary,
                    'start': {'dateTime': start_dt.isoformat(), 'timeZone': 'Asia/Kolkata'},
                    'end': {'dateTime': end_dt.isoformat(), 'timeZone': 'Asia/Kolkata'},
                }
                
                created_event = service.events().insert(calendarId='primary', body=event_body).execute()
                events_created.append({
                    "task": task_summary, 
                    "link": created_event.get('htmlLink')
                })
                print(f"SUCCESS: Created Google Calendar event for '{task_summary}'")
            except Exception as e:
                print(f"!!! Google API Error (Write): Could not create event for '{task_summary}'. Error: {e} !!!")

    return events_created

