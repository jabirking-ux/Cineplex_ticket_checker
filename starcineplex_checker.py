import json
import os
import time
from datetime import datetime
import requests
from notifier import Notifier

CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")
TARGET_URL = "https://starcineplex.com/movies/avengers-doomsday"
SHOWTIMES_URL = "https://starcineplex.com/showtimes"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-GB,en-US;q=0.9,en;q=0.8",
}

def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def check_tickets(notifier, target_movies):
    # Check the movie page ONLY for "Pick a showtime"
    try:
        resp = requests.get(TARGET_URL, headers=HEADERS, timeout=20)
        if resp.status_code == 200:
            if "pick a showtime" in resp.text.lower():
                notifier.notify_release(
                    movie_name="Avengers: Doomsday",
                    location_name="Star Cineplex",
                    show_date="Available Now",
                    booking_link=TARGET_URL,
                )
                return True
    except Exception as e:
        print(f"⚠️ Error checking {TARGET_URL}: {e}")

    return False

def main():
    config = load_config()
    target_movies = config.get("target_movies", ["Avengers: Doomsday", "Avengers Doomsday"])
    interval = int(config.get("check_interval_seconds", 60))

    notifier = Notifier(
        sound_alert=config.get("sound_alert", True),
        desktop_notification=config.get("desktop_notification", True),
        webhook_url=config.get("webhook_url", ""),
    )

    print("🎬 =====================================================")
    print("🎟️ STARCINEPLEX.COM TICKET CHECKER INITIALIZED")
    print("=====================================================")
    print(f"🎯 Target Movie(s) : {', '.join(target_movies)}")
    print(f"⏱️ Check Interval  : Every {interval} seconds")
    print("=====================================================\n")

    check_count = 0
    while True:
        check_count += 1
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{now}] 🔍 Check #{check_count}: Checking starcineplex.com...")
        found = check_tickets(notifier, target_movies)
        if found:
            print("🎉 TICKETS FOUND! Alert sent!")
        else:
            print("   No tickets released yet.")
        print(f"⏳ Waiting {interval} seconds until next check...")
        time.sleep(interval)

if __name__ == "__main__":
    main()
