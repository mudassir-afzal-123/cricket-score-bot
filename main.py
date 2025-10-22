import os
import requests
import time

from dotenv import load_dotenv
load_dotenv()

# 🔑 Replace with your actual keys
SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL")
CRICAPI_KEY = os.getenv("CRICAPI_KEY")

# 🏏 CricAPI endpoint for live matches
CRICAPI_URL = f"https://api.cricapi.com/v1/currentMatches?apikey={CRICAPI_KEY}"

def get_live_matches():
    """Fetch live cricket matches from CricAPI."""
    try:
        response = requests.get(CRICAPI_URL, timeout=10)
        response.raise_for_status()
        data = response.json()

        matches = data.get("data", [])
        live_matches = []

        for match in matches:
            if match.get("matchType") and match.get("matchStarted"):
                name = match.get("name")
                status = match.get("status")
                teams = f"{match['teamInfo'][0]['name']} vs {match['teamInfo'][1]['name']}"
                
                score_text = ""
                for s in match.get("score", []):
                    score_text += f"{s['inning']}: {s['r']}/{s['w']} in {s['o']} overs\n"

                live_matches.append(f"*{teams}*\n{name}\n{score_text.strip()}\n_Status:_ {status}\n")

        return live_matches or ["No live matches currently."]
    except Exception as e:
        return [f"Error fetching scores: {e}"]

def post_to_slack(message):
    """Send a message to Slack channel via webhook."""
    payload = {"text": message}
    requests.post(SLACK_WEBHOOK_URL, json=payload)

def main():
    print("🏏 Cricket Score Bot is running...")
    last_update = ""

    while True:
        live_matches = get_live_matches()
        message = "\n\n".join(live_matches)

        if message != last_update:
            post_to_slack(f"🏏 *Live Cricket Updates:*\n\n{message}")
            print("✅ Posted update to Slack.")
            last_update = message
        else:
            print("No new updates...")

        # ⏰ Wait 5 minutes before checking again
        time.sleep(300)

if __name__ == "__main__":
    main()
