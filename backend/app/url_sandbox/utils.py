import os
import re
import h5py
import joblib
import pandas as pd
from urllib.parse import urlparse

from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout, Input


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_DIR = os.path.abspath(
    os.path.join(BASE_DIR, "..", "neural_models", "url_analysis_model")
)

MODEL_PATH = os.path.join(MODEL_DIR, "url_model.h5")
PREPROCESS_PATH = os.path.join(MODEL_DIR, "url_preprocess.pkl")


def extract_url_features(url: str) -> dict:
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

    brand_keywords = [
        "google", "microsoft", "apple", "amazon", "paypal", "facebook",
        "instagram", "netflix", "bank", "dropbox", "outlook", "dhl",
        "onedrive", "office365", "ebay", "steam", "wise"
    ]

    return {
        "url_length": len(url),
        "domain_length": len(domain),
        "has_https": 1 if parsed.scheme == "https" else 0,
        "num_special_chars": len(special_chars),
        "num_digits": sum(c.isdigit() for c in url),
        "contains_brand_name": 1 if any(k in url.lower() for k in brand_keywords) else 0,
        "tld": tld,
        "char_diversity": char_diversity,
    }


def build_url_model(input_dim: int):
    return Sequential([
        Input(shape=(input_dim,)),
        Dense(64, activation="relu"),
        Dropout(0.3),
        Dense(32, activation="relu"),
        Dropout(0.2),
        Dense(16, activation="relu"),
        Dense(1, activation="sigmoid"),
    ])


def load_manual_h5_weights(model, path: str):
    with h5py.File(path, "r") as f:
        num_weights = int(f.attrs["num_weights"])
        weights = [f[f"weight_{i}"][()] for i in range(num_weights)]
    model.set_weights(weights)


def get_runtime_objects():
    preprocess = joblib.load(PREPROCESS_PATH)

    dummy = pd.DataFrame([{
    "url_length": 20,
    "domain_length": 10,
    "has_https": 1,
    "num_special_chars": 3,
    "num_digits": 0,
    "contains_brand_name": 0,
    "tld": "com",
    "char_diversity": 0.5,
}])

    X_dummy = preprocess.transform(dummy)
    if hasattr(X_dummy, "toarray"):
        X_dummy = X_dummy.toarray()

    input_dim = X_dummy.shape[1]

    model = build_url_model(input_dim)
    load_manual_h5_weights(model, MODEL_PATH)

    return model, preprocess


def analyze_url(url: str) -> dict:
    model, preprocess = get_runtime_objects()

    url = (url or "").strip()
    if not url:
        raise ValueError("URL is required.")

    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    features = extract_url_features(url)
    df = pd.DataFrame([features])

    X = preprocess.transform(df)
    if hasattr(X, "toarray"):
        X = X.toarray()

    prob = float(model.predict(X, verbose=0)[0][0])
    prediction = "malicious" if prob >= 0.5 else "clean"

    return {
        "url": url,
        "sandbox_result": {
            "features": features,
            "raw_vector_shape": list(X.shape)
        },
        "neural_analysis": {
            "prediction": prediction,
            "probability": round(prob, 6)
        }
    }


def analyze_urls_from_csv(csv_path: str) -> list:
    df = pd.read_csv(csv_path)

    if "url" not in df.columns:
        raise ValueError("CSV must contain a column named 'url'.")

    results = []
    for url in df["url"].dropna().astype(str):
        results.append(analyze_url(url))

    return results