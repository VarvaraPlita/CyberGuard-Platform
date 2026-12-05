import os
import csv
import random
import string
from datetime import datetime, timedelta
from urllib.parse import urlparse

# =========================
# CONFIG
# =========================
OUT_DIR = "./datasets"   # άλλαξέ το σε όποιο path θες
SEED = 42

N_BREACHED = 1200
N_NETWORK_LOGS = 6000
N_PHISHING_EMAILS = 8000
N_PHISHING_LEGIT_50K = 50000
N_THREAT_INPUTS = 1500
N_URL_ANALYSIS = 2500
N_URL_DATASET_50K = 50000

# Language split for email/threat text
P_LANG_EL = 0.35  # 35% Greek, 65% English

random.seed(SEED)

os.makedirs(OUT_DIR, exist_ok=True)

# =========================
# HELPERS
# =========================
def rchoice(seq):
    return seq[random.randrange(len(seq))]

def rand_dt(days_back=365):
    now = datetime.now()
    dt = now - timedelta(days=random.randint(0, days_back), minutes=random.randint(0, 1440))
    return dt.strftime("%Y-%m-%d %H:%M:%S")

def rand_id(prefix="", k=10):
    return prefix + "".join(random.choices(string.ascii_uppercase + string.digits, k=k))

def rand_email():
    names = ["maria", "nikos", "giannis", "sofia", "eleni", "kostas", "anna", "george", "petros", "irini",
             "john", "sarah", "mike", "alex", "chris", "emma", "oliver", "liam", "noah", "linda"]
    domains = ["gmail.com", "outlook.com", "yahoo.com", "proton.me", "netcompany.com", "example.com", "uni.gr"]
    return f"{rchoice(names)}.{random.randint(1,9999)}@{rchoice(domains)}"

def rand_ip():
    return ".".join(str(random.randint(1, 254)) for _ in range(4))

def rand_user_agent():
    uas = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 Version/17.0 Safari/605.1.15",
        "Mozilla/5.0 (X11; Linux x86_64) Gecko/20100101 Firefox/122.0",
        "curl/8.1.2",
        "python-requests/2.31.0",
    ]
    return rchoice(uas)

def rand_country():
    return rchoice(["GR", "DK", "DE", "SE", "US", "GB", "FR", "NL", "IT", "ES"])

def entropy_like(s: str) -> float:
    # simple character diversity proxy (not true entropy, but useful as feature)
    if not s:
        return 0.0
    uniq = len(set(s))
    return round(uniq / len(s), 4)

# =========================
# TEXT TEMPLATES
# =========================
BRANDS = ["Microsoft", "PayPal", "Netflix", "Google", "Apple", "DHL", "Amazon", "Meta", "Bank", "HR Portal"]
EL_URGENT = ["ΕΠΕΙΓΟΝ", "ΑΜΕΣΑ", "ΣΗΜΑΝΤΙΚΟ", "ΤΕΛΕΥΤΑΙΑ ΕΙΔΟΠΟΙΗΣΗ"]
EN_URGENT = ["URGENT", "ACTION REQUIRED", "IMPORTANT", "FINAL NOTICE"]

PHISH_SUBJ_EN = [
    "{urgent}: Verify your {brand} account",
    "{urgent}: Password expires today",
    "Security Alert: Unusual sign-in detected",
    "Invoice overdue - immediate payment required",
    "Confirm your identity to avoid suspension",
]
PHISH_SUBJ_EL = [
    "{urgent}: Επιβεβαίωση λογαριασμού {brand}",
    "{urgent}: Ο κωδικός σας λήγει σήμερα",
    "Ειδοποίηση ασφαλείας: Ύποπτη σύνδεση",
    "Ανεξόφλητο τιμολόγιο - άμεση πληρωμή",
    "Επιβεβαιώστε την ταυτότητά σας για να μην κλειδωθεί",
]

LEGIT_SUBJ_EN = [
    "Team meeting reminder",
    "Internal policy update",
    "Your monthly report is available",
    "Welcome to the platform",
    "Invoice attached (internal reference)",
]
LEGIT_SUBJ_EL = [
    "Υπενθύμιση συνάντησης ομάδας",
    "Ενημέρωση εσωτερικής πολιτικής",
    "Η μηνιαία αναφορά σας είναι διαθέσιμη",
    "Καλωσήρθατε στην πλατφόρμα",
    "Τιμολόγιο συνημμένο (εσωτερική αναφορά)",
]

PHISH_BODY_EN = [
    "Your account will be suspended in {mins} minutes. Verify here: {url}",
    "We detected unusual activity. Confirm your login details: {url}",
    "Payment failed. Update your billing information now: {url}",
    "Your mailbox is full. Increase quota here: {url}",
]
PHISH_BODY_EL = [
    "Ο λογαριασμός σας θα απενεργοποιηθεί σε {mins} λεπτά. Επιβεβαιώστε εδώ: {url}",
    "Εντοπίστηκε ύποπτη δραστηριότητα. Επιβεβαιώστε τα στοιχεία σύνδεσης: {url}",
    "Αποτυχία πληρωμής. Ενημερώστε τα στοιχεία σας: {url}",
    "Το γραμματοκιβώτιο είναι πλήρες. Αυξήστε το όριο εδώ: {url}",
]

LEGIT_BODY_EN = [
    "Hi team,\nReminder for tomorrow's meeting at 10:00.\nRegards,\nHR",
    "Your internal report is ready in the portal.\nThank you.",
    "Welcome! Please complete your profile in the internal system.",
    "Attached is the invoice for internal processing. No action required today.",
]
LEGIT_BODY_EL = [
    "Καλημέρα,\nΥπενθύμιση για τη συνάντηση αύριο στις 10:00.\nΕυχαριστώ,\nHR",
    "Η εσωτερική αναφορά σας είναι διαθέσιμη στο portal.\nΕυχαριστούμε.",
    "Καλωσήρθατε! Παρακαλώ ολοκληρώστε το προφίλ σας στο εσωτερικό σύστημα.",
    "Επισυνάπτεται το τιμολόγιο για εσωτερική επεξεργασία. Δεν απαιτείται ενέργεια σήμερα.",
]

# =========================
# URL GENERATION
# =========================
LEGIT_DOMAINS = [
    "www.google.com", "www.wikipedia.org", "www.microsoft.com", "www.apple.com",
    "www.netflix.com", "www.paypal.com", "www.amazon.com", "www.gov.gr", "www.europarl.europa.eu"
]
TLD_PHISH = ["com", "net", "info", "xyz", "top", "live"]
BRAND_TOKENS = ["microsoft", "paypal", "netflix", "google", "apple", "dhl", "amazon", "meta"]

def make_legit_url():
    dom = rchoice(LEGIT_DOMAINS)
    path = rchoice(["/", "/login", "/account", "/help", "/support", "/news", "/products"])
    scheme = rchoice(["https", "https", "https", "http"])  # mostly https
    return f"{scheme}://{dom}{path}"

def make_phish_domain():
    brand = rchoice(BRAND_TOKENS)
    tricks = [
        f"{brand}-secure-login",
        f"{brand}-verify",
        f"secure-{brand}-account",
        f"{brand}-support-center",
        f"{brand}-auth-update",
        f"{brand}-billing-check",
    ]
    dom = rchoice(tricks) + "." + rchoice(TLD_PHISH)
    # add typosquatting sometimes
    if random.random() < 0.25:
        dom = dom.replace("o", "0").replace("i", "1")
    return dom

def make_phish_url():
    dom = make_phish_domain()
    path = rchoice(["/verify", "/login", "/auth", "/confirm", "/update", "/security"])
    scheme = rchoice(["https", "http"])
    return f"{scheme}://{dom}{path}"

def url_features(u: str):
    p = urlparse(u)
    host = p.netloc
    scheme = p.scheme
    full = u
    specials = sum(1 for ch in full if ch in "-_@%?=&.")
    digits = sum(1 for ch in full if ch.isdigit())
    has_https = 1 if scheme == "https" else 0
    host_len = len(host)
    url_len = len(full)
    brand_hit = 1 if any(b in host.lower() for b in BRAND_TOKENS) else 0
    tld = host.split(".")[-1] if "." in host else ""
    return {
        "url_length": url_len,
        "domain_length": host_len,
        "has_https": has_https,
        "num_special_chars": specials,
        "num_digits": digits,
        "contains_brand_name": brand_hit,
        "tld": tld,
        "char_diversity": entropy_like(full),
    }

# =========================
# 1) breached_emails.csv
# =========================
def gen_breached_emails(path, n=N_BREACHED):
    platforms = ["LinkedIn", "Adobe", "Dropbox", "MyFitnessPal", "Canva", "Facebook", "Twitter", "Spotify", "Telegram", "ForumDump"]
    leaked_fields_sets = [
        "email;password",
        "email;password_hash",
        "email;username",
        "email;phone",
        "email;ip_address",
        "email;password;name",
    ]
    rows = []
    for _ in range(n):
        email = rand_email()
        breaches = random.randint(0, 3)
        if breaches == 0:
            # keep one row with "none" style - optional
            rows.append({
                "email": email,
                "platform": "",
                "breach_date": "",
                "leaked_data": ""
            })
        else:
            for _b in range(breaches):
                rows.append({
                    "email": email,
                    "platform": rchoice(platforms),
                    "breach_date": (datetime.now() - timedelta(days=random.randint(200, 4000))).strftime("%Y-%m-%d"),
                    "leaked_data": rchoice(leaked_fields_sets)
                })

    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["email", "platform", "breach_date", "leaked_data"])
        w.writeheader()
        w.writerows(rows)

# =========================
# 2) network_logs.csv
# =========================
def gen_network_logs(path, n=N_NETWORK_LOGS):
    actions = ["ALLOW", "BLOCK", "ALERT"]
    protocols = ["TCP", "UDP", "ICMP", "HTTP", "HTTPS", "DNS"]
    categories = ["web", "dns", "auth", "malware", "c2", "scan", "other"]
    rows = []
    for _ in range(n):
        src_ip = rand_ip()
        dst_ip = rand_ip()
        dst_port = rchoice([53, 80, 443, 22, 3389, 25, 110, 143, 587, 8080, 8443, random.randint(1024, 65535)])
        proto = rchoice(protocols)
        action = rchoice(actions)
        rows.append({
            "timestamp": rand_dt(180),
            "src_ip": src_ip,
            "dst_ip": dst_ip,
            "dst_port": dst_port,
            "protocol": proto,
            "action": action,
            "bytes_out": random.randint(40, 50000),
            "bytes_in": random.randint(40, 50000),
            "user_agent": rand_user_agent(),
            "category": rchoice(categories),
            "country": rand_country()
        })
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["timestamp","src_ip","dst_ip","dst_port","protocol","action","bytes_out","bytes_in","user_agent","category","country"]
        )
        w.writeheader()
        w.writerows(rows)

# =========================
# 3) phishing_emails.csv (smaller, "realistic structure")
# =========================
def gen_phishing_emails(path, n=N_PHISHING_EMAILS):
    rows = []
    for i in range(n):
        is_el = random.random() < P_LANG_EL
        brand = rchoice(BRANDS)
        urgent = rchoice(EL_URGENT if is_el else EN_URGENT)
        mins = random.choice([10, 15, 30, 60])
        # phish only in this dataset
        url = make_phish_url()
        subject_tpl = rchoice(PHISH_SUBJ_EL if is_el else PHISH_SUBJ_EN)
        body_tpl = rchoice(PHISH_BODY_EL if is_el else PHISH_BODY_EN)

        subject = subject_tpl.format(urgent=urgent, brand=brand)
        body = body_tpl.format(mins=mins, url=url)

        rows.append({
            "email_id": rand_id("E", 12),
            "timestamp": rand_dt(365),
            "from": f"{brand} Support <{rchoice(['billing','security','support','helpdesk'])}@{make_phish_domain()}>",
            "to": rand_email(),
            "subject": subject,
            "body": body,
            "language": "el" if is_el else "en",
            "label": "phishing"
        })

    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["email_id","timestamp","from","to","subject","body","language","label"])
        w.writeheader()
        w.writerows(rows)

# =========================
# 4) phishing_legit_dataset_50k.csv (balanced train dataset)
# =========================
def gen_phishing_legit_50k(path, n=N_PHISHING_LEGIT_50K):
    rows = []
    # balanced 50/50
    for i in range(n):
        label = "phishing" if i < n//2 else "legit"
        is_el = random.random() < P_LANG_EL
        brand = rchoice(BRANDS)
        urgent = rchoice(EL_URGENT if is_el else EN_URGENT)
        mins = random.choice([10, 15, 30, 60])

        if label == "phishing":
            url = make_phish_url()
            subject_tpl = rchoice(PHISH_SUBJ_EL if is_el else PHISH_SUBJ_EN)
            body_tpl = rchoice(PHISH_BODY_EL if is_el else PHISH_BODY_EN)
            sender_dom = make_phish_domain()
            from_addr = f"{brand} Support <{rchoice(['billing','security','support','helpdesk'])}@{sender_dom}>"
            has_link = 1
            has_attachment = 1 if random.random() < 0.15 else 0
        else:
            url = make_legit_url()
            subject_tpl = rchoice(LEGIT_SUBJ_EL if is_el else LEGIT_SUBJ_EN)
            body_tpl = rchoice(LEGIT_BODY_EL if is_el else LEGIT_BODY_EN)
            sender_dom = rchoice(["netcompany.com", "uni.gr", "internal.local", "hr.company.com", "finance.company.com"])
            from_addr = f"{rchoice(['HR','Finance','IT Support','Team Lead'])} <noreply@{sender_dom}>"
            has_link = 1 if random.random() < 0.25 else 0  # legit may contain links
            has_attachment = 1 if random.random() < 0.20 else 0

        subject = subject_tpl.format(urgent=urgent, brand=brand)
        body = body_tpl.format(mins=mins, url=url)

        rows.append({
            "email_id": rand_id("T", 12),
            "timestamp": rand_dt(730),
            "sender": from_addr,
            "recipient": rand_email(),
            "sender_domain": sender_dom,
            "subject": subject,
            "body": body,
            "has_link": has_link,
            "has_attachment": has_attachment,
            "language": "el" if is_el else "en",
            "label": label
        })

    random.shuffle(rows)  # avoid ordered labels

    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["email_id","timestamp","sender","recipient","sender_domain","subject","body","has_link","has_attachment","language","label"]
        )
        w.writeheader()
        w.writerows(rows)

# =========================
# 5) threat_inputs.csv (LLM module eval/prompt sanity)
# =========================
def gen_threat_inputs(path, n=N_THREAT_INPUTS):
    risks = ["low", "medium", "high"]
    scenarios_en = [
        ("I received an email saying my account will be locked and asking me to enter my password via a link.", "high"),
        ("A colleague sent me a document via internal chat; no links, normal context.", "low"),
        ("I got a text with a link to confirm delivery and it looks strange.", "medium"),
        ("Email claims payroll update and requests bank details urgently.", "high"),
    ]
    scenarios_el = [
        ("Έλαβα email ότι θα κλειδωθεί ο λογαριασμός μου και ζητά να βάλω κωδικό από link.", "high"),
        ("Μήνυμα από την ομάδα μου για συνάντηση. Χωρίς links, φυσιολογικό.", "low"),
        ("SMS με link για δήθεν παράδοση δέματος. Μου φαίνεται περίεργο.", "medium"),
        ("Email για αλλαγή IBAN μισθοδοσίας με επείγον τόνο.", "high"),
    ]
    rows = []
    for _ in range(n):
        is_el = random.random() < P_LANG_EL
        text, default_risk = rchoice(scenarios_el if is_el else scenarios_en)
        # add mild variation
        if random.random() < 0.25:
            text += " " + rchoice([
                "The sender seems unknown.",
                "Δεν γνωρίζω τον αποστολέα.",
                "It asks for verification.",
                "Ζητά επιβεβαίωση στοιχείων."
            ])
        # key signals based on risk
        if default_risk == "high":
            signals = "urgency;credential_request;suspicious_link"
            rec = "Do not click links; report; change password if interacted"
        elif default_risk == "medium":
            signals = "unknown_sender;link_present;low_context"
            rec = "Avoid interaction; verify via official channel"
        else:
            signals = "normal_context;no_credentials_requested"
            rec = "Proceed cautiously; verify sender if unsure"

        rows.append({
            "input_id": rand_id("TI", 10),
            "timestamp": rand_dt(365),
            "input_text": text,
            "language": "el" if is_el else "en",
            "risk_level": default_risk,
            "key_signals": signals,
            "recommended_action": rec
        })

    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["input_id","timestamp","input_text","language","risk_level","key_signals","recommended_action"])
        w.writeheader()
        w.writerows(rows)

# =========================
# 6) url_analysis.csv (module output logging / demo)
# =========================
def gen_url_analysis(path, n=N_URL_ANALYSIS):
    rows = []
    for _ in range(n):
        label = "phishing" if random.random() < 0.5 else "legit"
        u = make_phish_url() if label == "phishing" else make_legit_url()
        feats = url_features(u)

        # probability heuristic for demo logs (not training)
        if label == "phishing":
            prob = round(random.uniform(0.75, 0.99), 4)
        else:
            prob = round(random.uniform(0.01, 0.35), 4)

        rows.append({
            "analysis_id": rand_id("UA", 10),
            "timestamp": rand_dt(180),
            "url": u,
            "prediction": label,
            "probability": prob,
            "url_length": feats["url_length"],
            "domain_length": feats["domain_length"],
            "has_https": feats["has_https"],
            "num_special_chars": feats["num_special_chars"],
            "num_digits": feats["num_digits"],
            "contains_brand_name": feats["contains_brand_name"],
            "tld": feats["tld"],
            "char_diversity": feats["char_diversity"],
        })

    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f,
            fieldnames=[
                "analysis_id","timestamp","url","prediction","probability",
                "url_length","domain_length","has_https","num_special_chars","num_digits",
                "contains_brand_name","tld","char_diversity"
            ]
        )
        w.writeheader()
        w.writerows(rows)

# =========================
# 7) url_dataset_50k.csv (training dataset with features + label)
# =========================
def gen_url_dataset_50k(path, n=N_URL_DATASET_50K):
    rows = []
    for i in range(n):
        label = "phishing" if i < n//2 else "legit"
        u = make_phish_url() if label == "phishing" else make_legit_url()
        feats = url_features(u)
        rows.append({
            "url": u,
            "url_length": feats["url_length"],
            "domain_length": feats["domain_length"],
            "has_https": feats["has_https"],
            "num_special_chars": feats["num_special_chars"],
            "num_digits": feats["num_digits"],
            "contains_brand_name": feats["contains_brand_name"],
            "tld": feats["tld"],
            "char_diversity": feats["char_diversity"],
            "label": label
        })
    random.shuffle(rows)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["url","url_length","domain_length","has_https","num_special_chars","num_digits","contains_brand_name","tld","char_diversity","label"]
        )
        w.writeheader()
        w.writerows(rows)

# =========================
# RUN ALL
# =========================
def main():
    gen_breached_emails(os.path.join(OUT_DIR, "breached_emails.csv"))
    gen_network_logs(os.path.join(OUT_DIR, "network_logs.csv"))
    gen_phishing_emails(os.path.join(OUT_DIR, "phishing_emails.csv"))
    gen_phishing_legit_50k(os.path.join(OUT_DIR, "phishing_legit_dataset_50k.csv"))
    gen_threat_inputs(os.path.join(OUT_DIR, "threat_inputs.csv"))
    gen_url_analysis(os.path.join(OUT_DIR, "url_analysis.csv"))
    gen_url_dataset_50k(os.path.join(OUT_DIR, "url_dataset_50k.csv"))
    print(f"Done. Wrote datasets to: {os.path.abspath(OUT_DIR)}")

if __name__ == "__main__":
    main()
