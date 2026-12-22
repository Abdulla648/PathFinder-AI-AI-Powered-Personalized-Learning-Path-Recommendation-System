"""
Scikit-learn Training Pipeline for Student Sub-Concept Mastery Prediction.

Trains a RandomForestClassifier inside a StandardScaler pipeline on student
performance features (latest_score, average_score, score_delta, attempts_count,
repeated_mistakes, difficulty_level_encoded) and saves the model artifact
alongside evaluation metrics.
"""

import json
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

ARTIFACTS_DIR = Path(__file__).resolve().parent / "artifacts"
MODEL_PATH = ARTIFACTS_DIR / "mastery_model.joblib"
METRICS_PATH = ARTIFACTS_DIR / "metrics.json"

FEATURE_COLUMNS = [
    "latest_score",
    "average_score",
    "score_delta",
    "attempts_count",
    "repeated_mistakes",
    "difficulty_level_encoded",
]

TIER_LABELS = {
    0: "Needs Support",
    1: "Developing",
    2: "Proficient",
}


def generate_training_dataset(n_samples: int = 1200, random_state: int = 42) -> pd.DataFrame:
    """Create a realistic, noisy student-performance dataset for training and testing."""
    rng = np.random.default_rng(random_state)

    latest_score = rng.uniform(10, 100, n_samples)
    score_delta = rng.normal(loc=4.0, scale=15.0, size=n_samples).clip(-50, 50)
    average_score = (latest_score - 0.35 * score_delta + rng.normal(0, 6, n_samples)).clip(0, 100)
    attempts_count = rng.integers(1, 9, n_samples)
    difficulty_encoded = rng.integers(0, 3, n_samples)  # 0=Easy, 1=Medium, 2=Hard

    # Repeated mistakes correlate inversely with score and positively with attempts
    base_mistakes = np.maximum(0, (80 - average_score) / 18.0)
    repeated_mistakes = np.round(base_mistakes + rng.uniform(0, 1.5, n_samples)).astype(int).clip(0, 10)

    # Composite latent mastery signal with realistic variance
    latent = (
        0.52 * latest_score
        + 0.33 * average_score
        + 0.20 * score_delta
        + 4.5 * difficulty_encoded
        - 3.8 * repeated_mistakes
        + rng.normal(0, 4.5, n_samples)
    )

    tiers = np.where(latent >= 74.0, 2, np.where(latent >= 48.0, 1, 0))

    return pd.DataFrame(
        {
            "latest_score": np.round(latest_score, 2),
            "average_score": np.round(average_score, 2),
            "score_delta": np.round(score_delta, 2),
            "attempts_count": attempts_count,
            "repeated_mistakes": repeated_mistakes,
            "difficulty_level_encoded": difficulty_encoded,
            "mastery_tier": tiers,
        }
    )


def train_and_save_model() -> dict:
    """Train the Scikit-learn pipeline, evaluate on a test split, and save artifacts."""
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    df = generate_training_dataset()

    X = df[FEATURE_COLUMNS]
    y = df["mastery_tier"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    pipeline = Pipeline(
        [
            ("scaler", StandardScaler()),
            (
                "clf",
                RandomForestClassifier(
                    n_estimators=120,
                    max_depth=10,
                    min_samples_split=4,
                    random_state=42,
                ),
            ),
        ]
    )
    pipeline.fit(X_train, y_train)

    y_pred = pipeline.predict(X_test)
    acc = float(accuracy_score(y_test, y_pred))
    report = classification_report(
        y_test, y_pred, target_names=[TIER_LABELS[i] for i in range(3)], output_dict=True
    )

    clf = pipeline.named_steps["clf"]
    feature_importances = {
        col: round(float(imp), 4)
        for col, imp in zip(FEATURE_COLUMNS, clf.feature_importances_)
    }

    metrics = {
        "model_type": "RandomForestClassifier + StandardScaler",
        "trained_samples": int(len(X_train)),
        "test_samples": int(len(X_test)),
        "test_accuracy": round(acc, 4),
        "feature_importances": feature_importances,
        "classification_report": report,
    }

    joblib.dump(pipeline, MODEL_PATH)
    METRICS_PATH.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    return metrics


if __name__ == "__main__":
    result = train_and_save_model()
    print(f"Model trained successfully. Test accuracy: {result['test_accuracy']:.2%}")
