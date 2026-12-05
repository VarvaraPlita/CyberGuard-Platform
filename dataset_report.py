import os
import time
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix

# =========================
# CONFIG
# =========================
DATA_EMAIL = "datasets/phishing_legit_dataset_50k.csv"
REPORT_DIR = "reports"
RANDOM_STATE = 42
TEST_SIZE = 0.2
SAMPLE_TIMING = 200

os.makedirs(REPORT_DIR, exist_ok=True)

# =========================
# LOAD DATA
# =========================
df = pd.read_csv(DATA_EMAIL)

text_cols = [c for c in ["subject", "body", "sender", "recipient", "from", "to"] if c in df.columns]
X = df[text_cols].fillna("").agg(" ".join, axis=1)
y = df["label"]

# =========================
# SPLIT
# =========================
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=TEST_SIZE,
    random_state=RANDOM_STATE,
    stratify=y
)

# =========================
# MODEL
# =========================
pipeline = Pipeline([
    ("tfidf", TfidfVectorizer(max_features=50000, ngram_range=(1, 2))),
    ("clf", LogisticRegression(max_iter=300))
])

pipeline.fit(X_train, y_train)

# =========================
# EVALUATION
# =========================
y_pred = pipeline.predict(X_test)

report_str = classification_report(y_test, y_pred, digits=4)
cm = confusion_matrix(y_test, y_pred)

TN, FP, FN, TP = cm.ravel()

# =========================
# TIMING
# =========================
sample = X_test.sample(n=min(SAMPLE_TIMING, len(X_test)), random_state=RANDOM_STATE).tolist()
t0 = time.perf_counter()
_ = pipeline.predict(sample)
t1 = time.perf_counter()
avg_ms = (t1 - t0) / len(sample) * 1000

# =========================
# DATASET SUMMARY
# =========================
dataset_summary = {
    "total_samples": len(df),
    "phishing_samples": int((df["label"] == "phishing").sum()),
    "legit_samples": int((df["label"] == "legit").sum()),
    "train_samples": len(X_train),
    "test_samples": len(X_test),
}

if "language" in df.columns:
    lang_dist = df["language"].value_counts().to_dict()
else:
    lang_dist = {}

# =========================
# WRITE TEXT REPORT
# =========================
report_path = Path(REPORT_DIR) / "evaluation_report.txt"
with open(report_path, "w", encoding="utf-8") as f:
    f.write("PHISHING DETECTION – EVALUATION REPORT\n")
    f.write("=" * 45 + "\n\n")

    f.write("1. Dataset Summary\n")
    for k, v in dataset_summary.items():
        f.write(f"- {k}: {v}\n")

    if lang_dist:
        f.write("- language_distribution:\n")
        for k, v in lang_dist.items():
            f.write(f"  * {k}: {v}\n")

    f.write("\n2. Classification Metrics\n")
    f.write(report_str + "\n")

    f.write("3. Confusion Matrix\n")
    f.write("[[TN FP]\n [FN TP]]\n")
    f.write(f"{cm}\n")
    f.write(f"TN={TN}, FP={FP}, FN={FN}, TP={TP}\n\n")

    f.write("4. Performance\n")
    f.write(f"- Samples tested for timing: {len(sample)}\n")
    f.write(f"- Average inference time per email: {avg_ms:.2f} ms\n")

# =========================
# WRITE CSV METRICS
# =========================
metrics_csv = Path(REPORT_DIR) / "evaluation_metrics.csv"
metrics_df = pd.DataFrame([{
    "total_samples": dataset_summary["total_samples"],
    "phishing_samples": dataset_summary["phishing_samples"],
    "legit_samples": dataset_summary["legit_samples"],
    "TN": TN,
    "FP": FP,
    "FN": FN,
    "TP": TP,
    "avg_inference_ms": round(avg_ms, 2),
}])

metrics_df.to_csv(metrics_csv, index=False)

# =========================
# DONE
# =========================
print("Evaluation completed.")
print(f"Report written to: {report_path.resolve()}")
print(f"Metrics CSV written to: {metrics_csv.resolve()}")
