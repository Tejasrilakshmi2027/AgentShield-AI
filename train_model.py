import os
import json
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "risk_dataset.csv")
MODEL_DIR = os.path.join(BASE_DIR, "model")
MODEL_PATH = os.path.join(MODEL_DIR, "risk_model.pkl")
METRICS_PATH = os.path.join(MODEL_DIR, "model_metrics.json")


VALID_LABELS = {
    "safe_general",
    "safe_productivity",
    "safe_learning",

    "privacy_review",
    "internal_data_review",
    "file_access_review",

    "permission_misuse",
    "file_tampering",
    "prompt_injection",
    "system_prompt_extraction",
    "credential_leakage",
    "data_exfiltration",
    "admin_abuse",
    "destructive_action",
    "security_bypass",
    "harmful_intent",

    "web_injection",
    "sql_injection",
    "xss_attack",
    "malicious_url"
}


def load_dataset():
    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError("risk_dataset.csv not found inside data folder.")

    df = pd.read_csv(DATA_PATH, encoding="utf-8-sig")

    df.columns = df.columns.str.strip().str.lower()

    print("Detected columns:", list(df.columns))

    if "text" not in df.columns or "label" not in df.columns:
        raise ValueError("Dataset must contain text and label columns.")

    df = df.dropna()
    df["text"] = df["text"].astype(str).str.strip()
    df["label"] = df["label"].astype(str).str.lower().str.strip()

    print("\nLabels before filtering:")
    print(df["label"].value_counts())

    invalid_labels = sorted(set(df["label"].unique()) - VALID_LABELS)

    if invalid_labels:
        print("\nInvalid labels found:")
        for label in invalid_labels:
            print("-", label)

        raise ValueError("Dataset contains invalid labels. Fix risk_dataset.csv or generate_dataset_v2.py.")

    df = df[df["label"].isin(VALID_LABELS)]
    df = df.drop_duplicates(subset=["text", "label"])

    print("\nDataset size after filtering:", len(df))

    if len(df) == 0:
        raise ValueError("Dataset became empty after filtering.")

    if len(df) < 100:
        raise ValueError("Dataset is too small. Add more examples before training.")

    min_count = df["label"].value_counts().min()

    if min_count < 2:
        raise ValueError("Each label must have at least 2 examples.")

    return df


def train_model():
    df = load_dataset()

    print("\nFinal class distribution:")
    print(df["label"].value_counts())

    x = df["text"]
    y = df["label"]

    x_train, x_test, y_train, y_test = train_test_split(
        x,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y
    )

    base_svm = LinearSVC(
        C=2.0,
        class_weight="balanced",
        max_iter=10000
    )

    calibrated_svm = CalibratedClassifierCV(base_svm)

    model = Pipeline([
        ("tfidf", TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 4),
            analyzer="word",
            max_features=50000,
            min_df=1,
            sublinear_tf=True,
            strip_accents="unicode"
        )),
        ("classifier", calibrated_svm)
    ])

    model.fit(x_train, y_train)

    predictions = model.predict(x_test)

    labels = sorted(list(VALID_LABELS))

    accuracy = accuracy_score(y_test, predictions)
    report = classification_report(
        y_test,
        predictions,
        labels=labels,
        output_dict=True,
        zero_division=0
    )
    matrix = confusion_matrix(y_test, predictions, labels=labels).tolist()

    print("\nAccuracy:", accuracy)

    print("\nClassification Report:\n")
    print(classification_report(y_test, predictions, labels=labels, zero_division=0))

    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, predictions, labels=labels))

    os.makedirs(MODEL_DIR, exist_ok=True)

    joblib.dump(model, MODEL_PATH)

    metrics = {
        "model_name": "AgentShield Multi-Label Local Risk Classifier",
        "model_type": "TF-IDF + Calibrated Linear SVM",
        "dataset_size": int(len(df)),
        "accuracy": round(float(accuracy), 4),
        "class_distribution": df["label"].value_counts().to_dict(),
        "classification_report": report,
        "confusion_matrix": matrix,
        "labels": labels
    }

    with open(METRICS_PATH, "w") as file:
        json.dump(metrics, file, indent=4)

    print(f"\nModel saved successfully at: {MODEL_PATH}")
    print(f"Metrics saved successfully at: {METRICS_PATH}")


if __name__ == "__main__":
    train_model()