"""
Train the MrDetectionPortal fake job posting detector.

Steps:
1. Download fake_job_postings.csv from Kaggle.
2. Place it at data/fake_job_postings.csv.
3. Run: python train_model.py
"""

from __future__ import annotations

from pathlib import Path
import json

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "fake_job_postings.csv"
MODEL_PATH = BASE_DIR / "model" / "fake_job_model.joblib"
METRICS_PATH = BASE_DIR / "model" / "metrics.json"

TEXT_COLUMNS = [
    "title",
    "location",
    "department",
    "salary_range",
    "company_profile",
    "description",
    "requirements",
    "benefits",
    "employment_type",
    "required_experience",
    "required_education",
    "industry",
    "function",
]

BINARY_COLUMNS = ["telecommuting", "has_company_logo", "has_questions"]
TARGET_COLUMN = "fraudulent"


def build_text_features(df: pd.DataFrame) -> pd.Series:
    """Combine text and metadata into one NLP-ready text feature."""
    safe_df = df.copy()

    for column in TEXT_COLUMNS:
        if column not in safe_df.columns:
            safe_df[column] = ""
        safe_df[column] = safe_df[column].fillna("").astype(str)

    for column in BINARY_COLUMNS:
        if column not in safe_df.columns:
            safe_df[column] = 0
        safe_df[column] = safe_df[column].fillna(0).astype(int)

    text_part = safe_df[TEXT_COLUMNS].agg(" ".join, axis=1)
    meta_part = (
        " telecommuting_" + safe_df["telecommuting"].astype(str)
        + " has_company_logo_" + safe_df["has_company_logo"].astype(str)
        + " has_questions_" + safe_df["has_questions"].astype(str)
    )
    return text_part + meta_part


def main() -> None:
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found at {DATA_PATH}. Download fake_job_postings.csv from Kaggle "
            "and place it inside the data folder."
        )

    df = pd.read_csv(DATA_PATH)
    if TARGET_COLUMN not in df.columns:
        raise ValueError(f"Expected target column '{TARGET_COLUMN}' in the CSV file.")

    df = df.dropna(subset=[TARGET_COLUMN]).copy()
    df[TARGET_COLUMN] = df[TARGET_COLUMN].astype(int)

    X = build_text_features(df)
    y = df[TARGET_COLUMN]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y,
    )

    pipeline = Pipeline(
        steps=[
            (
                "tfidf",
                TfidfVectorizer(
                    stop_words="english",
                    max_features=50000,
                    ngram_range=(1, 2),
                    min_df=2,
                    lowercase=True,
                ),
            ),
            (
                "classifier",
                LogisticRegression(
                    max_iter=1200,
                    class_weight="balanced",
                    solver="liblinear",
                    random_state=42,
                ),
            ),
        ]
    )

    pipeline.fit(X_train, y_train)
    y_pred = pipeline.predict(X_test)
    y_proba = pipeline.predict_proba(X_test)[:, 1]

    report = classification_report(y_test, y_pred, output_dict=True, zero_division=0)
    matrix = confusion_matrix(y_test, y_pred).tolist()
    roc_auc = float(roc_auc_score(y_test, y_proba))

    metrics = {
        "accuracy": report["accuracy"],
        "roc_auc": roc_auc,
        "classification_report": report,
        "confusion_matrix": matrix,
        "rows_used": int(len(df)),
        "fraudulent_rows": int(y.sum()),
        "real_rows": int((y == 0).sum()),
    }

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {
            "pipeline": pipeline,
            "text_columns": TEXT_COLUMNS,
            "binary_columns": BINARY_COLUMNS,
            "target_column": TARGET_COLUMN,
        },
        MODEL_PATH,
    )
    METRICS_PATH.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    print("✅ Model trained successfully!")
    print(f"📦 Saved model to: {MODEL_PATH}")
    print(f"📊 Saved metrics to: {METRICS_PATH}")
    print(json.dumps({"accuracy": metrics["accuracy"], "roc_auc": metrics["roc_auc"]}, indent=2))


if __name__ == "__main__":
    main()
