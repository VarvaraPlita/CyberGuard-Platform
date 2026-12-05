import json
import sqlite3
import time
import requests
from pathlib import Path

# =====================================
# PATHS
# =====================================
BASE_PATH = Path(r"C:\Users\barba\Desktop\cyberguard-platform")

STATS_PATH = BASE_PATH / "stats.json"
DB_PATH = BASE_PATH / "users.db"

# Αν τα αρχεία είναι αλλού, άλλαξέ τα εδώ:
# STATS_PATH = BASE_PATH / "backend" / "app" / "stats.json"
# DB_PATH = BASE_PATH / "backend" / "app" / "users.db"

# =====================================
# 1. LOAD STATS.JSON
# =====================================
if not STATS_PATH.exists():
    raise FileNotFoundError(f"Δεν βρέθηκε το stats.json στο {STATS_PATH}")

with open(STATS_PATH, "r", encoding="utf-8") as f:
    stats = json.load(f)

print("\n========== STATS.JSON ==========")
print(stats)

phishing_scans = int(stats.get("phishing_emails_analyzed", 0))
breach_searches = int(stats.get("breached_emails_checked", 0))
url_scans = int(stats.get("urls_analyzed", 0))

number_of_scans = phishing_scans + url_scans
total_searches = phishing_scans + breach_searches + url_scans

print("\n========== PLATFORM COUNTS ==========")
print("Phishing scans   :", phishing_scans)
print("Breach searches  :", breach_searches)
print("URL scans        :", url_scans)
print("Number of scans  :", number_of_scans)
print("Total searches   :", total_searches)

# =====================================
# 2. REGISTERED USERS FROM SQLITE
# =====================================
if not DB_PATH.exists():
    raise FileNotFoundError(f"Δεν βρέθηκε το users.db στο {DB_PATH}")

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

# βρες όλους τους πίνακες
cur.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = [row[0] for row in cur.fetchall()]

print("\n========== SQLITE TABLES ==========")
print(tables)

registered_users = None

# προσπάθησε πρώτα για users table
candidate_tables = ["users", "user", "accounts", "app_users"]

for table in candidate_tables:
    if table in tables:
        cur.execute(f"SELECT COUNT(*) FROM {table}")
        registered_users = cur.fetchone()[0]
        print(f"\n[INFO] Users counted from table: {table}")
        break

# fallback: αν δεν υπάρχει προφανές table, δοκίμασε όλα
if registered_users is None:
    for table in tables:
        try:
            cur.execute(f"PRAGMA table_info({table})")
            cols = [row[1].lower() for row in cur.fetchall()]

            if any(c in cols for c in ["username", "email", "password", "hashed_password"]):
                cur.execute(f"SELECT COUNT(*) FROM {table}")
                registered_users = cur.fetchone()[0]
                print(f"\n[INFO] Users counted from inferred table: {table}")
                break
        except Exception:
            pass

conn.close()

if registered_users is None:
    registered_users = 0
    print("\n[WARN] Δεν βρέθηκε ξεκάθαρος users table. Επιστρέφω 0 προσωρινά.")

print("Registered users :", registered_users)

# =====================================
# 3. AVERAGE RESPONSE TIME
# =====================================
# Βάλε εδώ live endpoints της πλατφόρμας σου
# Αν το backend τρέχει τοπικά σε FastAPI:
ENDPOINTS = [
    ("phishing", "POST", "http://127.0.0.1:8000/phishing/predict", {
        "subject": "Urgent account verification",
        "body": "Please verify your account immediately by clicking this link."
    }),
    ("breach", "POST", "http://127.0.0.1:8000/breach/check_email_breach", {
        "email": "test@example.com"
    }),
    ("url", "POST", "http://127.0.0.1:8000/url-sandbox/analyze", {
        "url": "http://paypal-secure-login.xyz/verify"
    }),
]

response_times = []

print("\n========== RESPONSE TIME TEST ==========")

for name, method, url, payload in ENDPOINTS:
    try:
        start = time.perf_counter()

        if method == "POST":
            r = requests.post(url, json=payload, timeout=30)
        else:
            r = requests.get(url, timeout=30)

        end = time.perf_counter()
        elapsed = end - start
        response_times.append(elapsed)

        print(f"{name:<10} | status={r.status_code} | time={elapsed:.4f}s")

    except Exception as e:
        print(f"{name:<10} | ERROR: {e}")

if response_times:
    avg_response_time = sum(response_times) / len(response_times)
else:
    avg_response_time = None

print("\n========== FINAL PLATFORM METRICS ==========")
print("Registered users     :", registered_users)
print("Number of scans      :", number_of_scans)
print("Total searches       :", total_searches)

if avg_response_time is not None:
    print(f"Average response time: {avg_response_time:.4f} sec")
else:
    print("Average response time: Δεν υπολογίστηκε (τα endpoints δεν απάντησαν)")