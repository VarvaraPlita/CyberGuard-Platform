import os
import re
import random
import pandas as pd
from urllib.parse import urlparse

random.seed(42)

OUTPUT_PATH = r"C:\Users\barba\Desktop\cyberguard-platform\datasets\url_dataset_50k.csv"
N_SAMPLES = 50000
LEGIT_RATIO = 0.5

BRANDS = [
    "google", "microsoft", "apple", "amazon", "paypal", "facebook",
    "instagram", "netflix", "dropbox", "outlook", "github", "openai",
    "linkedin", "adobe", "spotify", "steam", "ebay", "dhl"
]

LEGIT_DOMAINS = [
    "google.com", "microsoft.com", "apple.com", "amazon.com", "paypal.com",
    "facebook.com", "instagram.com", "netflix.com", "dropbox.com",
    "outlook.com", "github.com", "openai.com", "linkedin.com",
    "adobe.com", "spotify.com", "steamcommunity.com", "ebay.com", "dhl.com",
    "wikipedia.org", "bbc.com", "nytimes.com", "gov.gr", "mit.edu"
]

LEGIT_TLDS = ["com", "org", "net", "edu", "gov", "io", "gr"]
PHISH_TLDS = ["ru", "xyz", "top", "click", "info", "work", "shop", "site", "online"]

LEGIT_PATHS = [
    "", "/home", "/products", "/about", "/support", "/contact",
    "/login", "/signin", "/account", "/docs", "/pricing",
    "/dashboard", "/settings", "/help", "/security"
]

LEGIT_QUERIES = [
    "", "", "", "?ref=home", "?lang=en", "?utm_source=newsletter",
    "?page=1", "?session=abc123"
]

PHISH_WORDS = [
    "login", "verify", "secure", "update", "account", "reset",
    "confirm", "billing", "suspended", "signin", "authentication",
    "wallet", "alert", "security-check", "webscr", "validate"
]

SEPARATORS = ["-", "_", "."]
SAFE_SUBDOMAINS = ["www", "app", "mail", "docs", "portal", "help", "support"]


def contains_brand_name(url: str) -> int:
    url_lower = url.lower()
    return 1 if any(b in url_lower for b in BRANDS) else 0


def extract_features(url: str) -> dict:
    parsed = urlparse(url)
    domain = parsed.netloc.lower()

    if not domain and parsed.path:
        domain = parsed.path.lower()

    tld = "unknown"
    if "." in domain:
        parts = domain.split(".")
        if parts[-1]:
            tld = parts[-1]

    special_chars = re.findall(r"[^a-zA-Z0-9]", url)
    char_diversity = round(len(set(url)) / len(url), 4) if len(url) > 0 else 0.0

    return {
        "url": url,
        "url_length": len(url),
        "domain_length": len(domain),
        "has_https": 1 if parsed.scheme == "https" else 0,
        "num_special_chars": len(special_chars),
        "num_digits": sum(c.isdigit() for c in url),
        "contains_brand_name": contains_brand_name(url),
        "tld": tld,
        "char_diversity": char_diversity,
    }


def random_digits(k=3):
    return "".join(random.choices("0123456789", k=k))


def make_legit_url():
    domain = random.choice(LEGIT_DOMAINS)
    scheme = random.choices(["https", "http"], weights=[0.92, 0.08])[0]

    # μερικά legit brand URLs με subdomains
    if random.random() < 0.35:
        sub = random.choice(SAFE_SUBDOMAINS)
        if not domain.startswith(sub + "."):
            domain = f"{sub}.{domain}"

    path = random.choice(LEGIT_PATHS)
    query = random.choice(LEGIT_QUERIES)

    # λίγες ρεαλιστικές αριθμητικές προσθήκες
    if random.random() < 0.10 and path:
        path = f"{path}/{random.randint(1,999)}"

    return f"{scheme}://{domain}{path}{query}"


def make_phish_domain():
    brand = random.choice(BRANDS)
    sep1 = random.choice(SEPARATORS)
    sep2 = random.choice(SEPARATORS)

    style = random.randint(1, 6)

    if style == 1:
        # fake domain with suspicious tld
        domain = f"{brand}{sep1}{random.choice(PHISH_WORDS)}{sep2}{random.choice(PHISH_WORDS)}.{random.choice(PHISH_TLDS)}"

    elif style == 2:
        # subdomain abuse
        legit_root = random.choice(["security-check", "verify-user", "safe-auth", "account-review"])
        domain = f"{brand}{sep1}{random.choice(PHISH_WORDS)}.{legit_root}.{random.choice(PHISH_TLDS)}"

    elif style == 3:
        # typo + suspicious tld
        typo_brand = brand.replace("o", "0").replace("i", "1").replace("e", "3")
        domain = f"{typo_brand}{sep1}{random.choice(PHISH_WORDS)}.{random.choice(PHISH_TLDS)}"

    elif style == 4:
        # numeric poisoning
        domain = f"{brand}{random_digits(2)}{sep1}{random.choice(PHISH_WORDS)}.{random.choice(PHISH_TLDS)}"

    elif style == 5:
        # impersonation with nested subdomain
        domain = f"{brand}.{random.choice(['auth-check','login-secure','verify-now'])}.{random.choice(PHISH_TLDS)}"

    else:
        # mixed phishing domain
        domain = f"{random.choice(PHISH_WORDS)}-{brand}-{random.choice(PHISH_WORDS)}.{random.choice(PHISH_TLDS)}"

    return domain


def make_phish_url():
    domain = make_phish_domain()
    scheme = random.choices(["http", "https"], weights=[0.70, 0.30])[0]

    path_parts = random.sample(PHISH_WORDS, k=random.randint(1, 3))
    path = "/" + "/".join(path_parts)

    if random.random() < 0.55:
        path += f"/{random_digits(random.randint(2,6))}"

    query = ""
    if random.random() < 0.55:
        query = f"?session={random_digits(6)}&id={random_digits(4)}"

    if random.random() < 0.20:
        # occasional @ trick
        domain = f"{random.choice(BRANDS)}-support@{domain}"

    return f"{scheme}://{domain}{path}{query}"


def build_dataset(n_samples=50000, legit_ratio=0.5):
    rows = []

    n_legit = int(n_samples * legit_ratio)
    n_phish = n_samples - n_legit

    for _ in range(n_legit):
        url = make_legit_url()
        row = extract_features(url)
        row["label"] = "legit"
        rows.append(row)

    for _ in range(n_phish):
        url = make_phish_url()
        row = extract_features(url)
        row["label"] = "phishing"
        rows.append(row)

    random.shuffle(rows)
    return pd.DataFrame(rows)


if __name__ == "__main__":
    df = build_dataset(N_SAMPLES, LEGIT_RATIO)

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    df.to_csv(OUTPUT_PATH, index=False, encoding="utf-8")

    print(f"Saved dataset to: {OUTPUT_PATH}")
    print(df.head())
    print(df['label'].value_counts())