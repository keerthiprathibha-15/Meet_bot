import subprocess
from pathlib import Path
import sys


def launch_bot_for_meeting(meet_link: str, duration_minutes: int):
    """
    Launches the Playwright bot (bot.js) as a new background process,
    passing the meeting's specific duration.
    """
    print(f"\n--- BOT LAUNCHER: Starting bot for meeting: {meet_link} for {duration_minutes} minutes ---")

    bot_script_path = Path(__file__).parent.parent.parent / "playwright-bot" / "bot.js"
    
    if not bot_script_path.exists():
        print(f"!!! LAUNCH ERROR: bot.js not found at expected path: {bot_script_path} !!!")
        return


    command = [
        "node",
        str(bot_script_path),
        meet_link,
        str(duration_minutes) 
    ]
    
    try:
        bot_log_path = Path(__file__).parent.parent / "bot.log"
        with open(bot_log_path, 'a') as log_file:
            subprocess.Popen(command, stdout=log_file, stderr=log_file, shell=False)
        
        print(f"SUCCESS: Bot process launched. See bot.log for its output.")
        print("--- BOT LAUNCHER: Task complete ---\n")
    except Exception as e:
        print(f"!!! LAUNCH ERROR: Failed to start the bot process. Error: {e} !!!")

