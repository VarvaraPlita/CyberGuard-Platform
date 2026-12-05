import os
import joblib
import re
import string

BASE_DIR = os.path.dirname(__file__)
MODEL_DIR = os.path.join(BASE_DIR, "model")

model_path = os.path.join(MODEL_DIR, "phishing_model.pkl")
vectorizer_path = os.path.join(MODEL_DIR, "tfidf_vectorizer.pkl")

model = joblib.load(model_path)
vectorizer = joblib.load(vectorizer_path)


def clean_text(text):
    text = str(text).lower()

    allowed_punct = "./:-_@"
    punctuation_to_remove = "".join(ch for ch in string.punctuation if ch not in allowed_punct)
    text = re.sub(f"[{re.escape(punctuation_to_remove)}]", " ", text)

    text = re.sub(r"\s+", " ", text)
    return text.strip()


def predict_phishing(subject, body):
    text = f"{subject} {body}"
    cleaned = clean_text(text)

    X = vectorizer.transform([cleaned])

    prediction = model.predict(X)[0]

    # classes_ πρέπει να περιέχει legit / phishing
    probs = model.predict_proba(X)[0]
    class_probs = dict(zip(model.classes_, probs))

    phishing_probability = float(class_probs.get("phishing", 0.0))
    legit_probability = float(class_probs.get("legit", 0.0))

    return {
        "prediction": prediction,
        "probability": phishing_probability,
        "legit_probability": legit_probability
    }