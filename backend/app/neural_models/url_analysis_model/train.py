import os
import h5py
import joblib
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score

from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout, Input
from tensorflow.keras.callbacks import EarlyStopping
from tensorflow.keras.optimizers import Adam


BASE_DIR = os.path.dirname(__file__)
DATA_PATH = r"C:\Users\barba\Desktop\cyberguard-platform\datasets\url_dataset_50k.csv"
OUTPUT_DIR = BASE_DIR

os.makedirs(OUTPUT_DIR, exist_ok=True)

# =========================
# Load dataset
# =========================
df = pd.read_csv(DATA_PATH)

required_cols = {
    "url",
    "url_length",
    "domain_length",
    "has_https",
    "num_special_chars",
    "num_digits",
    "contains_brand_name",
    "tld",
    "char_diversity",
    "label",
}
missing = required_cols - set(df.columns)
if missing:
    raise ValueError(f"Dataset missing required columns: {missing}")

df = df.dropna(subset=["label"]).copy()
df["label"] = df["label"].astype(str).str.strip().str.lower()

print("Unique labels before mapping:")
print(df["label"].unique())

label_mapping = {
    "phishing": 1,
    "legit": 0,
}

df = df[df["label"].isin(label_mapping.keys())].copy()
df["label"] = df["label"].map(label_mapping)

print("Dataset shape:", df.shape)
print("Label distribution:")
print(df["label"].value_counts(normalize=True))

# =========================
# Features / target
# =========================
feature_columns = [
"url_length",
"domain_length",
"has_https",
"num_special_chars",
"num_digits",
"tld",
"char_diversity"
]

X = df[feature_columns].copy()
y = df["label"].copy()

# =========================
# Train / test split
# =========================
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y,
)

# =========================
# Preprocessing
# =========================
numeric_features = [
"url_length",
"domain_length",
"has_https",
"num_special_chars",
"num_digits",
"char_diversity"
]
categorical_features = ["tld"]

preprocessor = ColumnTransformer(
    transformers=[
        ("num", StandardScaler(), numeric_features),
        ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_features),
    ]
)

X_train_processed = preprocessor.fit_transform(X_train)
X_test_processed = preprocessor.transform(X_test)

if hasattr(X_train_processed, "toarray"):
    X_train_processed = X_train_processed.toarray()
if hasattr(X_test_processed, "toarray"):
    X_test_processed = X_test_processed.toarray()

print("Processed train shape:", X_train_processed.shape)
print("Processed test shape:", X_test_processed.shape)

# =========================
# Build model
# =========================
input_dim = X_train_processed.shape[1]

model = Sequential([
    Input(shape=(input_dim,)),
    Dense(64, activation="relu"),
    Dropout(0.3),
    Dense(32, activation="relu"),
    Dropout(0.2),
    Dense(16, activation="relu"),
    Dense(1, activation="sigmoid"),
])

model.compile(
    optimizer=Adam(learning_rate=0.001),
    loss="binary_crossentropy",
    metrics=["accuracy"],
)

early_stopping = EarlyStopping(
    monitor="val_loss",
    patience=4,
    restore_best_weights=True,
)

model.fit(
    X_train_processed,
    y_train,
    validation_split=0.2,
    epochs=20,
    batch_size=64,
    callbacks=[early_stopping],
    verbose=1,
)

# =========================
# Evaluation
# =========================
y_prob = model.predict(X_test_processed, verbose=0).flatten()
y_pred = (y_prob >= 0.5).astype(int)

print("\nAccuracy:", accuracy_score(y_test, y_pred))
print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))
print("\nClassification Report:")
print(classification_report(y_test, y_pred, digits=4))

# =========================
# Save artifacts
# =========================
preprocess_path = os.path.join(OUTPUT_DIR, "url_preprocess.pkl")
model_path = os.path.join(OUTPUT_DIR, "url_model.h5")

joblib.dump(preprocessor, preprocess_path)

# Χειροκίνητο save weights σε h5 με δικό μας format
weights = model.get_weights()
with h5py.File(model_path, "w") as f:
    f.attrs["num_weights"] = len(weights)
    f.attrs["input_dim"] = input_dim
    for i, arr in enumerate(weights):
        f.create_dataset(f"weight_{i}", data=arr)

print(f"\nSaved preprocessor to: {preprocess_path}")
print(f"Saved manual H5 weights to: {model_path}")