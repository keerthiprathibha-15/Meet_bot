from dotenv import load_dotenv
load_dotenv()
import os
from google_auth_oauthlib.flow import InstalledAppFlow

# MODIFIED: Only readonly scope is needed now for the autonomous agent.
SCOPES = ['https://www.googleapis.com/auth/calendar.readonly']
CLIENT_SECRETS_PATH = os.environ.get("GOOGLE_CLIENT_SECRETS_PATH", "credentials/credentials.json")
TOKEN_PATH = os.environ.get("GOOGLE_TOKEN_PATH", "credentials/token.json")

def create_token():
    print("Starting Google OAuth flow to generate a new token...")
    if not os.path.exists(CLIENT_SECRETS_PATH):
        print(f"!!! ERROR: Client secrets file not found at '{CLIENT_SECRETS_PATH}'. !!!")
        return
    flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRETS_PATH, SCOPES)
    creds = flow.run_local_server(port=0)
    os.makedirs(os.path.dirname(TOKEN_PATH), exist_ok=True)
    with open(TOKEN_PATH, "w") as f:
        f.write(creds.to_json())
    print(f"\nSUCCESS: New token with updated permissions saved to '{TOKEN_PATH}'")

if __name__ == "__main__":
    create_token()

