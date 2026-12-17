import os

from faster_whisper import WhisperModel
import traceback


print("Loading local faster-whisper model (this may take a moment on first run)...")

model = WhisperModel("base", device="cpu", compute_type="int8")
print("Local faster-whisper model loaded successfully.")


def transcribe_webm_bytes(webm_path):
    
    if not os.path.exists(webm_path):
        print(f"Transcription Error: The audio file was not found at {webm_path}")
        return "[LOCAL TRANSCRIPTION FAILED: Audio file not found]"
        
    try:
        print(f"Starting local transcription for: {os.path.basename(webm_path)}...")
        
        
        segments, info = model.transcribe(webm_path, beam_size=5)
        
        
        transcript = "".join(segment.text for segment in segments).strip()
        
        print(f"Detected language '{info.language}' with probability {info.language_probability*100:.2f}%")
        print("Local transcription complete.")
        return transcript

    except Exception as e:
        print("!!! An error occurred during local transcription !!!")
        print(f"Error Type: {type(e).__name__}")
        print(f"Error Details: {e}")
        print("--- Full Traceback ---")
        traceback.print_exc()
        print("----------------------")
        return f"[LOCAL TRANSCRIPTION FAILED: See backend terminal for details]"

