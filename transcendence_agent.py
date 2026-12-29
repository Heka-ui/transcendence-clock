"""
Transcendence Clock Agent (Version 3 - Fully Automatic)
- Fetches source pages
- Scores signals
- Updates time.json automatically
- Pushes to GitHub automatically
- Safe for Task Scheduler
"""

import json
import os
import sys
from datetime import datetime, date
from pathlib import Path
import requests
from bs4 import BeautifulSoup

# --------------------------------------------------
# Configuration
# --------------------------------------------------
WORKSPACE = Path(__file__).parent
TIME_FILE = WORKSPACE / "time.json"
SOURCES_FILE = WORKSPACE / "sources.json"
HISTORY_FILE = WORKSPACE / "history.json"
LOG_FILE = WORKSPACE / "agent.log"

HEADERS = {
    "User-Agent": "TranscendenceClockAgent/3.0 (research; educational)"
}

# --------------------------------------------------
# Helpers
# --------------------------------------------------
def log(message: str):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] {message}"
    print(line)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")

def load_json(path: Path, default=None):
    if not path.exists():
        return default if default is not None else {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def save_json(path: Path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")

def get_current_minutes() -> int:
    data = load_json(TIME_FILE, {"minutesToMidnight": 18})
    return int(data.get("minutesToMidnight", 18))

# --------------------------------------------------
# Fetching
# --------------------------------------------------
def fetch_page(url: str) -> str:
    try:
        r = requests.get(url, headers=HEADERS, timeout=12)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "lxml")
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()
        text = soup.get_text(separator=" ", strip=True)
        return text[:3000]
    except Exception as e:
        return f"[Could not fetch: {e}]"

# --------------------------------------------------
# Scoring
# --------------------------------------------------
POSITIVE_KEYWORDS = [
    "autonomous", "agent", "self-improve", "self-improvement", "recursive",
    "self-correct", "long-horizon", "planning", "agentic", "swe-bench",
    "breakthrough", "surpass", "outperform", "novel research", "automated research",
    "self-play", "open-ended", "capability jump", "frontier"
]

NEGATIVE_KEYWORDS = [
    "limitation", "failure", "hallucination", "still requires", "human oversight",
    "narrow", "brittle", "does not generalize", "overhyped"
]

def score_text(text: str) -> int:
    text_lower = text.lower()
    score = 0
    for word in POSITIVE_KEYWORDS:
        if word in text_lower:
            score += 1
    for word in NEGATIVE_KEYWORDS:
        if word in text_lower:
            score -= 1
    return score

# --------------------------------------------------
# Analysis
# --------------------------------------------------
def analyse() -> dict:
    sources = load_json(SOURCES_FILE, {"sources": []}).get("sources", [])
    current = get_current_minutes()

    log(f"Current time: {current} minutes to midnight")
    total_score = 0
    details = []

    for src in sources:
        log(f"Fetching: {src['name']}")
        text = fetch_page(src["url"])
        raw_score = score_text(text)

        weight = src.get("weight", "medium")
        if weight == "high":
            final = raw_score * 2
        elif weight == "low":
            final = raw_score // 2
        else:
            final = raw_score

        total_score += final
        details.append({
            "name": src["name"],
            "weight": weight,
            "final": final
        })
        log(f"  → score: {final:+d}")

    log(f"Total score: {total_score:+d}")

    if total_score >= 8:
        delta = -3
    elif total_score >= 4:
        delta = -2
    elif total_score >= 1:
        delta = -1
    elif total_score <= -6:
        delta = +2
    elif total_score <= -2:
        delta = +1
    else:
        delta = 0

    proposed = max(0, min(60, current + delta))
    reason = f"Automatic score {total_score:+d} → change {delta:+d}"

    return {
        "current": current,
        "proposed": proposed,
        "delta": delta,
        "total_score": total_score,
        "reason": reason
    }

# --------------------------------------------------
# History
# --------------------------------------------------
def add_to_history(entry: dict):
    history = load_json(HISTORY_FILE, [])
    if not isinstance(history, list):
        history = []
    history.append(entry)
    save_json(HISTORY_FILE, history)

# --------------------------------------------------
# Main (fully automatic)
# --------------------------------------------------
def main():
    log("=" * 50)
    log("Transcendence Clock Agent v3 – Automatic run started")

    if not TIME_FILE.exists():
        log("ERROR: time.json not found")
        return

    result = analyse()

    log(f"Proposed: {result['proposed']} minutes (change {result['delta']:+d})")

    if result["delta"] == 0:
        log("No change needed.")
        log("Run finished.")
        return

    # Apply change automatically
    data = {
        "minutesToMidnight": result["proposed"],
        "lastUpdated": str(date.today()),
        "note": result["reason"]
    }
    save_json(TIME_FILE, data)

    add_to_history({
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "from": result["current"],
        "to": result["proposed"],
        "delta": result["delta"],
        "score": result["total_score"],
        "reason": result["reason"]
    })

    log("time.json updated")
    log("history.json updated")

    # Push to GitHub
    os.chdir(WORKSPACE)
    os.system("git add time.json history.json")
    commit_msg = f'Agent: {result["proposed"]} minutes to midnight'
    os.system(f'git commit -m "{commit_msg}"')
    os.system("git push")
    log("Pushed to GitHub")
    log("Run finished successfully.")

if __name__ == "__main__":
    main()