"""
Transcendence Clock Agent (Version 2)
- Fetches source pages
- Simple scoring system
- History log
- Semi-automatic (you still approve)
"""

import json
import os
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

HEADERS = {
    "User-Agent": "TranscendenceClockAgent/2.0 (research; educational)"
}

# --------------------------------------------------
# Helpers
# --------------------------------------------------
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
# Simple keyword scoring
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
# Main analysis
# --------------------------------------------------
def analyse() -> dict:
    sources = load_json(SOURCES_FILE, {"sources": []})["sources"]
    current = get_current_minutes()

    print("\n" + "="*65)
    print("TRANSCENDENCE CLOCK AGENT v2")
    print("="*65)
    print(f"Current: {current} minutes to midnight\n")

    total_score = 0
    details = []

    for src in sources:
        print(f"Fetching: {src['name']} ...")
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
            "raw": raw_score,
            "final": final
        })
        print(f"   → score: {final:+d}")

    print("\n" + "-"*65)
    print("Scoring summary")
    print("-"*65)
    for d in details:
        print(f"  {d['name']:<30} {d['final']:+d}  ({d['weight']})")
    print(f"\nTotal score: {total_score:+d}")

    # Convert score to suggested change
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
    reason = f"Automatic score {total_score:+d} → suggested change {delta:+d}"

    return {
        "current": current,
        "proposed": proposed,
        "delta": delta,
        "total_score": total_score,
        "reason": reason,
        "details": details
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
# Main
# --------------------------------------------------
def main():
    if not TIME_FILE.exists():
        print("ERROR: time.json not found")
        return

    result = analyse()

    print("\n" + "="*65)
    print("PROPOSAL")
    print("="*65)
    print(f"Current:   {result['current']} min to midnight")
    print(f"Proposed:  {result['proposed']} min to midnight")
    print(f"Change:    {result['delta']:+d}")
    print(f"Reason:    {result['reason']}")
    print("="*65)

    if result["delta"] == 0:
        print("\nNo change recommended.")
        return

    approve = input("\nApply this change? (yes/no): ").strip().lower()

    if approve in ("yes", "y"):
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

        print("\n✓ time.json updated")
        print("✓ history.json updated")

        push = input("Push to GitHub so the live clock updates? (yes/no): ").strip().lower()
        if push in ("yes", "y"):
            os.system("git add time.json history.json")
            commit_msg = f'Agent: {result["proposed"]} minutes to midnight'
            os.system(f'git commit -m "{commit_msg}"')
            os.system("git push")
            print("✓ Pushed. Live site will update shortly.")
        else:
            print("Skipped push.")
    else:
        print("\nNo changes made.")

if __name__ == "__main__":
    main()