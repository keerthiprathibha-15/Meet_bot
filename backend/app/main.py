# THESE TWO LINES MUST BE THE VERY FIRST THING IN THIS FILE
from dotenv import load_dotenv
load_dotenv()

# ALL OTHER IMPORTS GO BELOW
import os
import uuid
import json
import time
from pathlib import Path
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
import base64
from datetime import datetime, timedelta, timezone
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.date import DateTrigger
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

# Import all the agent's "hands" and "brain" modules
from . import database
from . import calendar_integration as cal
from .email_sender import send_reminder_email, send_summary_to_host
from . import llm_processor
from .transcriber import transcribe_webm_bytes
from .bot_launcher import launch_bot_for_meeting

# --- Main Application Setup ---
app = FastAPI(title="Fully Autonomous AI Meeting Agent")
scheduler = BackgroundScheduler(timezone=timezone.utc)

# ... (Directory Setup and WebSocket endpoint remain the same) ...
RECORDINGS_DIR = Path(__file__).parent.parent / "audio_recordings"
TRANSCRIPTS_DIR = Path(__file__).parent.parent / "transcripts"
RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)
TRANSCRIPTS_DIR.mkdir(parents=True, exist_ok=True)
active_recordings = {}

# --- Autonomous Agent Functions ---

def send_meeting_reminders(event_id, title):
    """The job to send reminders to people who have not accepted."""
    print(f"\n--- REMINDER JOB TRIGGERED for meeting '{title}' ---")
    pending_attendees = database.get_pending_and_declined_attendees(event_id)
    if pending_attendees:
        reminder_body = llm_processor.compose_reminder_email_body(title)
        send_reminder_email(pending_attendees, title, reminder_body)
    else:
        print("All attendees have accepted. No reminders needed.")
    database.mark_reminders_as_sent(event_id)
    print("--- REMINDER JOB COMPLETE ---\n")

def agent_heartbeat():
    """The main recurring task for the autonomous agent."""
    print(f"\n--- AGENT HEARTBEAT [{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] ---")
    
    print("AGENT SENSE: Checking Google Calendar...")
    for event in cal.get_upcoming_events():
        if database.is_new_event(event['id']):
            meet_link = event.get('hangoutLink')
            if len(event.get('attendees', [])) > 1 and meet_link:
                title = event.get('summary', 'No Title')
                print(f"AGENT SENSE: Found new meeting to manage: '{title}'")
                database.add_meeting_to_monitor(event)

                start_time_str = event['start'].get('dateTime')
                end_time_str = event['end'].get('dateTime')

                if start_time_str and end_time_str:
                    start_time_utc = datetime.fromisoformat(start_time_str)
                    
                    try:
                        local_tz = ZoneInfo("Asia/Kolkata")
                    except ZoneInfoNotFoundError:
                        local_tz = timezone(timedelta(hours=5, minutes=30))

                    start_time_local = start_time_utc.astimezone(local_tz)
                    
                    if start_time_utc > datetime.now(timezone.utc):
                        # Schedule the reminder
                        reminder_time_utc = start_time_utc - timedelta(minutes=5)
                        if reminder_time_utc > datetime.now(timezone.utc):
                            reminder_time_local = reminder_time_utc.astimezone(local_tz)
                            scheduler.add_job(
                                send_meeting_reminders,
                                trigger=DateTrigger(run_date=reminder_time_utc),
                                args=[event['id'], title],
                                id=f"reminder_{event['id']}",
                                replace_existing=True
                            )
                            print(f"AGENT ACTION: Reminder scheduled for {reminder_time_local.strftime('%Y-%m-%d %H:%M:%S')} (Your Local Time)")

                        # Schedule the bot launch
                        duration_minutes = int((datetime.fromisoformat(end_time_str) - start_time_utc).total_seconds() / 60)
                        if duration_minutes > 0:
                            scheduler.add_job(
                                launch_bot_for_meeting,
                                trigger=DateTrigger(run_date=start_time_utc),
                                args=[meet_link, duration_minutes],
                                id=f"bot_launch_{event['id']}",
                                replace_existing=True
                            )
                            print(f"AGENT ACTION: Bot scheduled to attend meeting at {start_time_local.strftime('%Y-%m-%d %H:%M:%S')} (Your Local Time) for {duration_minutes} minutes.")

    print("AGENT MEMORY: Syncing RSVPs with Google Calendar...")
    database.CURSOR.execute("SELECT event_id FROM meetings WHERE reminders_sent = 0")
    for row in database.CURSOR.fetchall():
        event_id = row[0]
        for attendee in cal.get_event_rsvps(event_id):
            if not attendee.get('organizer', False):
                database.update_attendee_status(event_id, attendee['email'], attendee['responseStatus'])
        time.sleep(1)
    print("--- HEARTBEAT COMPLETE ---\n")

# --- FastAPI Server and Recorder Logic ---

@app.on_event("startup")
def startup_event():
    print("--- SERVER STARTING UP: ACTIVATING AUTONOMOUS AGENT ---")
    scheduler.add_job(agent_heartbeat, 'interval', minutes=2, id='agent_heartbeat_job', misfire_grace_time=60)
    scheduler.start()
    agent_heartbeat()
    print("--- AUTONOMOUS AGENT IS NOW RUNNING IN THE BACKGROUND ---")

@app.on_event("shutdown")
def shutdown_event():
    scheduler.shutdown()
    database.CONN.close()
    print("--- AGENT AND SERVER SHUT DOWN ---")

@app.get("/")
async def root():
    return {"message": "Fully Autonomous AI Meeting Agent is running 🚀."}

@app.websocket("/ws-audio")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    session_id = f"recording_{uuid.uuid4().hex}"
    audio_filename = f"{session_id}.webm"
    audio_save_path = RECORDINGS_DIR / audio_filename
    active_recordings[websocket] = str(audio_save_path)
    print(f"AUTONOMOUS BOT CONNECTED. Recording to: {audio_filename}")
    try:
        while True:
            msg = await websocket.receive_text()
            obj = json.loads(msg)
            if obj.get("type") == "audio_chunk":
                audio_bytes = base64.b64decode(obj.get("audio_b64"))
                with open(audio_save_path, "ab" ) as f:
                    f.write(audio_bytes)
    except WebSocketDisconnect:
        print("\nBot has left the meeting. Finalizing full analysis pipeline...")
        final_audio_path = active_recordings.pop(websocket, None)
        if final_audio_path and os.path.exists(final_audio_path):
            # Step 1: Transcribe
            full_transcript = transcribe_webm_bytes(final_audio_path)
            # Step 2: Analyze
            analysis_result = llm_processor.process_transcript_and_extract(full_transcript)
            # Step 3: Create Calendar Events from the analysis
            events_created = cal.create_calendar_event_if_needed(analysis_result)
            
            # Step 4: Display the full analysis in the terminal
            print("\n" + "✅"*15 + " --- RECORDING ANALYSIS COMPLETE --- " + "✅"*15)
            print("\n[ Meeting Summary ]")
            print(analysis_result.get("summary", "No summary generated."))
            print("\n[ Deadlines & Tasks Extracted ]")
            print(json.dumps(analysis_result.get("deadlines", []), indent=2))
            if events_created:
                print("\n[ Google Calendar Events Created ]")
                for event in events_created:
                    print(f"- Task: {event['task']}\n  Link: {event['link']}")
            else:
                print("\n[ Google Calendar Events Created ]\nNo deadlines found to create calendar events.")
            print("\n" + "✅"*51 + "\n")
            
            # Step 5: Email the simple summary text to the host
            send_summary_to_host(analysis_result.get("summary", "No summary was generated."))
    except Exception as e:
        print(f"An unexpected error occurred in the websocket loop: {e}")
    finally:
        active_recordings.pop(websocket, None)
        print("Connection closed.")

