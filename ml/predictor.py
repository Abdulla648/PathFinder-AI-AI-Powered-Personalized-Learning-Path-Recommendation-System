import json
from typing import Any, Dict, List
import joblib
import numpy as np
import pandas as pd

from ml.train_model import (
    FEATURE_COLUMNS,
    METRICS_PATH,
    MODEL_PATH,
    TIER_LABELS,
    train_and_save_model,
)

DIFFICULTY_MAP = {"Easy": 0, "Medium": 1, "Hard": 2}


def _load_model_and_metrics():
    if not MODEL_PATH.exists() or not METRICS_PATH.exists():
        train_and_save_model()
    model = joblib.load(MODEL_PATH)
    metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    return model, metrics


def _calibrate_confidence(raw_conf: float, attempts_count: int) -> tuple[float, bool]:
    """Cap confidence on low-sample rows so 1-attempt predictions are not overconfident."""
    if attempts_count <= 1:
        capped = min(raw_conf, 75.0)
        return round(capped, 1), True
    if attempts_count == 2:
        capped = min(raw_conf, 88.0)
        return round(capped, 1), True
    return round(raw_conf, 1), False


def _build_reason_tags(
    latest_score: float,
    delta: float,
    attempts_count: int,
    repeated_mistakes: int,
    tier_label: str,
) -> List[str]:
    """Return 1-2 concise feature/rule signal tags explaining the predicted tier."""
    tags: List[str] = []
    if tier_label == "Needs Support":
        if latest_score < 50.0:
            tags.append(f"Low accuracy ({latest_score:.0f}%)")
        if repeated_mistakes > 0:
            tags.append(f"Repeated mistakes ({repeated_mistakes})")
        elif delta < 0:
            tags.append(f"Negative delta ({delta:+.0f}%)")
        elif attempts_count <= 1:
            tags.append("Single attempt (low sample)")
    elif tier_label == "Developing":
        tags.append(f"Mid-range accuracy ({latest_score:.0f}%)")
        if delta > 0:
            tags.append(f"Improving ({delta:+.0f}%)")
        elif repeated_mistakes > 0:
            tags.append(f"Repeated mistakes ({repeated_mistakes})")
        elif attempts_count <= 1:
            tags.append("Single attempt (low sample)")
    else:
        tags.append(f"High accuracy ({latest_score:.0f}%)")
        if delta > 0:
            tags.append(f"Positive trend ({delta:+.0f}%)")
        elif attempts_count <= 1:
            tags.append("Single attempt (capped)")
    return tags[:2]


def predict_student_mastery(performance_records: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Run genuine Scikit-learn predictions on a student's actual SubConceptPerformance records.
    Clearly separates ML predictions from rule-based threshold classification.
    """
    model, metrics = _load_model_and_metrics()

    if not performance_records:
        return {
            "ml_enabled": True,
            "model_metadata": {
                "model_type": metrics.get("model_type"),
                "test_accuracy": metrics.get("test_accuracy"),
                "trained_samples": metrics.get("trained_samples"),
                "feature_importances": metrics.get("feature_importances"),
            },
            "overall_readiness_score": 0.0,
            "predicted_tier": "Needs Support",
            "sub_concept_predictions": [],
            "note": "Complete at least one quiz so the Scikit-learn model can evaluate your performance vectors.",
        }

    rows = []
    for r in performance_records:
        prev = r.get("previous_score")
        latest = float(r.get("latest_score", 0.0))
        delta = latest - float(prev) if prev is not None else 0.0
        rows.append(
            {
                "latest_score": latest,
                "average_score": float(r.get("average_score", latest)),
                "score_delta": delta,
                "attempts_count": int(r.get("attempts_count", 1)),
                "repeated_mistakes": int(r.get("repeated_mistakes", 0)),
                "difficulty_level_encoded": DIFFICULTY_MAP.get(
                    r.get("recommended_difficulty", "Medium"), 1
                ),
            }
        )

    df = pd.DataFrame(rows, columns=FEATURE_COLUMNS)
    preds = model.predict(df)
    probs = model.predict_proba(df)

    sub_predictions = []
    readiness_values = []
    for idx, r in enumerate(performance_records):
        tier_id = int(preds[idx])
        tier_label = TIER_LABELS[tier_id]
        tier_prob = probs[idx]
        # Weighted readiness index: 0*p0 + 55*p1 + 100*p2
        readiness = float(np.dot(tier_prob, [0.0, 55.0, 100.0]))
        readiness_values.append(readiness)

        raw_conf = float(np.max(tier_prob)) * 100.0
        attempts_count = int(rows[idx]["attempts_count"])
        calibrated_conf, is_calibrated = _calibrate_confidence(raw_conf, attempts_count)
        reason_tags = _build_reason_tags(
            latest_score=float(rows[idx]["latest_score"]),
            delta=float(rows[idx]["score_delta"]),
            attempts_count=attempts_count,
            repeated_mistakes=int(rows[idx]["repeated_mistakes"]),
            tier_label=tier_label,
        )

        sub_predictions.append(
            {
                "sub_concept": r.get("sub_concept", ""),
                "topic": r.get("topic", ""),
                "rule_based_status": r.get("status", ""),
                "ml_predicted_tier": tier_label,
                "ml_confidence": calibrated_conf,
                "confidence_calibrated": is_calibrated,
                "reason_tags": reason_tags,
                "readiness_index": round(readiness, 1),
            }
        )

    overall_readiness = round(float(np.mean(readiness_values)), 1)
    overall_tier = (
        "Proficient"
        if overall_readiness >= 75.0
        else ("Developing" if overall_readiness >= 48.0 else "Needs Support")
    )

    return {
        "ml_enabled": True,
        "model_metadata": {
            "model_type": metrics.get("model_type"),
            "test_accuracy": metrics.get("test_accuracy"),
            "trained_samples": metrics.get("trained_samples"),
            "feature_importances": metrics.get("feature_importances"),
        },
        "overall_readiness_score": overall_readiness,
        "predicted_tier": overall_tier,
        "sub_concept_predictions": sub_predictions,
        "note": (
            "Predictions generated by a trained Scikit-learn RandomForestClassifier "
            "using your actual quiz accuracy, improvement delta, attempts, and repeated mistakes."
        ),
    }
