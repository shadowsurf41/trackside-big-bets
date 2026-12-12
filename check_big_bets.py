"""Check Trackside Market Signals for new Big Bets and push an alert via ntfy.

Runs on a schedule in GitHub Actions. Remembers which alerts it has already
sent in seen.json (committed back to the repo by the workflow).
"""
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

FEED = "https://trackside.co.nz/api/get-market-signals?page=1&numPerPage=50&type=BIG_BET"
SEEN_FILE = Path(__file__).with_name("seen.json")
NTFY_TOPIC = os.environ.get("NTFY_TOPIC", "").strip()
NZ = ZoneInfo("Pacific/Auckland")
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/131.0 Safari/537.36",
    "Accept": "application/json",
    "Referer": "https://trackside.co.nz/market-signals",
}


def fetch_items():
    req = urllib.request.Request(FEED, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r).get("data", {}).get("items", []) or []


def nz_time(iso):
    try:
        dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
        return dt.astimezone(NZ).strftime("%-I:%M%p").lower()
    except Exception:
        return "?"


def notify(item):
    title = f"Big Bet: {item.get('runnerNumber')}. {item.get('runnerName')}"
    body = (
        f"{item.get('meetingName')} R{item.get('raceNumber')} "
        f"(starts {nz_time(item.get('raceStart', ''))})\n"
        f"{item.get('details', '')} {item.get('productTypeName', '')}".strip()
    )
    link = item.get("tabUrl") or "https://trackside.co.nz/market-signals"
    req = urllib.request.Request(
        f"https://ntfy.sh/{NTFY_TOPIC}",
        data=body.encode("utf-8"),
        headers={"Title": title.encode("utf-8"), "Click": link, "Tags": "moneybag"},
        method="POST",
    )
    urllib.request.urlopen(req, timeout=30).read()


def main():
    if not NTFY_TOPIC:
        sys.exit("NTFY_TOPIC secret is not set")

    seen = set(json.loads(SEEN_FILE.read_text())) if SEEN_FILE.exists() else set()
    first_run = not SEEN_FILE.exists()

    items = fetch_items()
    new = [i for i in items if i.get("id") and i["id"] not in seen]
    print(f"{len(items)} big bets in feed, {len(new)} new")

    # On the very first run, just record what's there so you don't get a flood.
    if not first_run:
        for item in sorted(new, key=lambda i: i.get("createdAt", "")):
            notify(item)

    # Keep the file small: remember the newest 500 ids (old list order kept, new ones appended).
    old = json.loads(SEEN_FILE.read_text()) if SEEN_FILE.exists() else []
    merged = old + [i["id"] for i in new]
    SEEN_FILE.write_text(json.dumps(merged[-500:], indent=0))


if __name__ == "__main__":
    main()
