import os
import openai
import json

# --- Groq Client Setup ---
client = openai.OpenAI(
    api_key=os.environ.get("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
)

# --- MODEL CONFIGURATION ---
# Using the models you requested.
REMINDER_MODEL = "llama-3.1-8b-instant"
SUMMARY_MODEL = "llama-3.1-8b-instant"

# --- Prompts for the AI Brain ---
REMINDER_PROMPT = """
You are a helpful AI assistant. Your task is to compose a polite, friendly, and brief reminder email for a meeting that is about to start. The body of the email should be 1-2 sentences.

Compose a reminder for a meeting titled: "{meeting_title}"
"""

# This prompt correctly asks for both a summary and deadlines.
SUMMARY_PROMPT = """
You are a helpful assistant that analyzes meeting transcripts. Your task is to provide a brief summary and extract any tasks or deadlines into a structured JSON format. Based on the transcript below, provide a 1-2 sentence summary and identify any specific deadlines mentioned.

Reply ONLY with a valid JSON object in this format:
{{
  "summary": "A brief 1-2 sentence summary of the meeting.",
  "deadlines": [
    {{
      "task": "The specific task or event with a deadline",
      "deadline_iso": "The deadline converted to YYYY-MM-DDTHH:MM:SS format"
    }}
  ]
}}

Transcript:
---
{transcript}
---
"""

def compose_reminder_email_body(meeting_title: str) -> str:
    """Asks the AI to generate the text for a reminder email."""
    if not client.api_key:
        return f"Hi there! This is a friendly reminder that the '{meeting_title}' meeting starts in 5 minutes."
    try:
        resp = client.chat.completions.create(model=REMINDER_MODEL, messages=[{"role":"user", "content": REMINDER_PROMPT.format(meeting_title=meeting_title)}], max_tokens=100, temperature=0.7)
        return resp.choices[0].message.content.strip()
    except Exception as e:
        print(f"!!! LLM ERROR (Reminder): {e} !!!")
        return f"Hi there! This is a friendly reminder that the '{meeting_title}' meeting starts in 5 minutes."

def process_transcript_and_extract(transcript: str):
    """Sends the transcript to Groq to be summarized and analyzed for deadlines."""
    if not client.api_key:
        return {"summary": "Processing failed: GROQ_API_KEY not set.", "deadlines": []}
    if not transcript or transcript.startswith("[LOCAL"):
        return {"summary": "Transcription failed or produced no text.", "deadlines": []}
    try:
        resp = client.chat.completions.create(model=SUMMARY_MODEL, messages=[{"role":"user", "content": SUMMARY_PROMPT.format(transcript=transcript)}], max_tokens=500, temperature=0.0)
        content = resp.choices[0].message.content.strip()
        json_start = content.find('{')
        json_end = content.rfind('}') + 1
        return json.loads(content[json_start:json_end])
    except Exception as e:
        print(f"!!! LLM ERROR (Summary): {e} !!!")
        return {"summary": "An error occurred during AI analysis.", "deadlines": []}

