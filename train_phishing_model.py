import os
import pandas as pd
import re
import string
import joblib

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "datasets", "phishing_legit_dataset_50k.csv")
MODEL_DIR = os.path.join(BASE_DIR, "model")

os.makedirs(MODEL_DIR, exist_ok=True)


def clean_text(text):
    text = str(text).lower()

    # ΔΕΝ αφαιρούμε τα urls
    # Κρατάμε . / : - γιατί είναι χρήσιμα για phishing patterns
    allowed_punct = "./:-_@"
    punctuation_to_remove = "".join(ch for ch in string.punctuation if ch not in allowed_punct)
    text = re.sub(f"[{re.escape(punctuation_to_remove)}]", " ", text)

    # Κρατάμε digits
    text = re.sub(r"\s+", " ", text)
    return text.strip()


# Load dataset
df = pd.read_csv(DATA_PATH)

df["subject"] = df["subject"].fillna("")
df["body"] = df["body"].fillna("")
df["text"] = df["subject"] + " " + df["body"]
df["clean_text"] = df["text"].apply(clean_text)

# Labels
# Περιμένουμε labels: legit / phishing
df["label"] = df["label"].astype(str).str.strip().str.lower()

X = df["clean_text"]
y = df["label"]

# Split
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# Better TF-IDF
vectorizer = TfidfVectorizer(
    max_features=15000,
    ngram_range=(1, 2),
    min_df=2
)

X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec = vectorizer.transform(X_test)

# Better model
model = LogisticRegression(
    max_iter=2000,
    class_weight="balanced"
)

model.fit(X_train_vec, y_train)

# Evaluate
y_pred = model.predict(X_test_vec)
print("\nClassification Report:\n")
print(classification_report(y_test, y_pred))

# Save
joblib.dump(model, os.path.join(MODEL_DIR, "phishing_model.pkl"))
joblib.dump(vectorizer, os.path.join(MODEL_DIR, "tfidf_vectorizer.pkl"))

print("\n✅ Model and vectorizer saved in model folder")