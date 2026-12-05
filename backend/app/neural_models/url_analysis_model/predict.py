import joblib
import numpy as np
from tensorflow.keras.models import load_model

model = load_model("url_model.h5")
preprocess = joblib.load("url_preprocess.pkl")

def predict_url_features(payload: dict):
    """
    payload must include:
      url_length, domain_length, has_https, num_special_chars, num_digits,
      contains_brand_name, char_diversity, tld
    """
    required = [
        "url_length", "domain_length", "has_https", "num_special_chars",
        "num_digits", "contains_brand_name", "char_diversity", "tld"
    ]
    missing = [k for k in required if k not in payload]
    if missing:
        raise ValueError(f"Missing keys: {missing}")

    X = {
        "url_length": [payload["url_length"]],
        "domain_length": [payload["domain_length"]],
        "has_https": [payload["has_https"]],
        "num_special_chars": [payload["num_special_chars"]],
        "num_digits": [payload["num_digits"]],
        "contains_brand_name": [payload["contains_brand_name"]],
        "char_diversity": [payload["char_diversity"]],
        "tld": [str(payload["tld"])],
    }

    import pandas as pd
    X_df = pd.DataFrame(X)

    Xp = preprocess.transform(X_df)
    Xp = Xp.toarray() if hasattr(Xp, "toarray") else Xp

    p = float(model.predict(Xp, verbose=0)[0][0])
    label = "phishing" if p >= 0.5 else "legit"
    return {"prediction": label, "probability": round(p, 4)}

if __name__ == "__main__":
    example = {
        "url_length": 38,
        "domain_length": 24,
        "has_https": 1,
        "num_special_chars": 3,
        "num_digits": 0,
        "contains_brand_name": 1,
        "char_diversity": 0.47,
        "tld": "top"
    }
    print(predict_url_features(example))
