import os
import json

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATS_FILE = os.path.join(BASE_DIR, "stats.json")

DEFAULT_STATS = {
    "emails_analyzed": 0,
    "urls_analyzed": 0,
    "breach_checks": 0,
    "threat_analyses": 0
}


def _ensure_stats_file():
    if not os.path.exists(STATS_FILE):
        with open(STATS_FILE, "w", encoding="utf-8") as f:
            json.dump(DEFAULT_STATS, f, indent=2)


def get_stats():
    _ensure_stats_file()
    with open(STATS_FILE, "r", encoding="utf-8") as f:
        stats = json.load(f)

    # αν υπάρχει παλιό schema, το φτιάχνουμε
    normalized = {
        "emails_analyzed": int(stats.get("emails_analyzed", stats.get("phishing_emails_analyzed", 0))),
        "urls_analyzed": int(stats.get("urls_analyzed", 0)),
        "breach_checks": int(stats.get("breach_checks", stats.get("breached_emails_checked", 0))),
        "threat_analyses": int(stats.get("threat_analyses", 0)),
    }

    # σώζουμε normalized schema μία φορά για να καθαρίσει
    save_stats(normalized)
    return normalized


def save_stats(stats):
    with open(STATS_FILE, "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=2)


def increment_stat(stat_name):
    stats = get_stats()
    if stat_name not in stats:
        stats[stat_name] = 0
    stats[stat_name] += 1
    save_stats(stats)