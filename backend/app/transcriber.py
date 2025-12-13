import os
# MODIFIED: Switched to the 'faster-whisper' library, a stable and efficient alternative.
from faster_whisper import WhisperModel
import traceback

# --- Model Loading ---
# This line loads the 'faster-whisper' model. It will download files on the first run.
print("Loading local faster-whisper model (this may take a moment on first run)...")
# "base" is a good balance of speed and accuracy for testing.
# Using compute_type="int8" is recommended for compatibility and speed on CPU.
model = WhisperModel("base", device="cpu", compute_type="int8")
print("Local faster-whisper model loaded successfully.")


def transcribe_webm_bytes(webm_path):
    """
    Transcribes an audio file using the local faster-whisper model.
    This is completely free and does not require an API key.
    """
    if not os.path.exists(webm_path):
        print(f"Transcription Error: The audio file was not found at {webm_path}")
        return "[LOCAL TRANSCRIPTION FAILED: Audio file not found]"
        
    try:
        print(f"Starting local transcription for: {os.path.basename(webm_path)}...")
        
        # The API for this library is very similar. It returns segments of text.
        segments, info = model.transcribe(webm_path, beam_size=5)
        
        # We join all the transcribed segments together to form the full transcript.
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

