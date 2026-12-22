import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
BACKEND_ROOT = PROJECT_ROOT / "backend"
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.services.analysis_service import classify_score, recommend_next_difficulty
from ml.train_model import train_and_save_model
from ml.predictor import predict_student_mastery


def test_rule_based_classification_thresholds():
    assert classify_score(90.0)[0] == "Strong"
    assert classify_score(80.0)[0] == "Strong"
    assert classify_score(65.0)[0] == "Average"
    assert classify_score(50.0)[0] == "Average"
    assert classify_score(40.0)[0] == "Weak"


def test_adaptive_difficulty_recommendation():
    diff_strong, _ = recommend_next_difficulty(85.0, previous_score=60.0)
    assert diff_strong == "Hard"

    diff_avg, _ = recommend_next_difficulty(60.0, previous_score=40.0)
    assert diff_avg == "Medium"

    diff_weak, _ = recommend_next_difficulty(30.0)
    assert diff_weak == "Easy"


def test_ml_model_training_and_prediction():
    metrics = train_and_save_model()
    assert metrics["test_accuracy"] >= 0.75

    sample_records = [
        {
            "sub_concept": "Declaration",
            "topic": "Variables",
            "latest_score": 92.0,
            "previous_score": 80.0,
            "average_score": 86.0,
            "attempts_count": 2,
            "repeated_mistakes": 0,
            "recommended_difficulty": "Hard",
            "status": "Strong",
        },
        {
            "sub_concept": "For Loop",
            "topic": "Loops",
            "latest_score": 30.0,
            "previous_score": 35.0,
            "average_score": 32.5,
            "attempts_count": 2,
            "repeated_mistakes": 4,
            "recommended_difficulty": "Easy",
            "status": "Weak",
        },
    ]

    prediction = predict_student_mastery(sample_records)
    assert prediction["ml_enabled"] is True
    assert len(prediction["sub_concept_predictions"]) == 2
    assert prediction["sub_concept_predictions"][0]["ml_predicted_tier"] == "Proficient"
    assert prediction["sub_concept_predictions"][1]["ml_predicted_tier"] == "Needs Support"
    assert len(prediction["sub_concept_predictions"][1]["reason_tags"]) >= 1

    # Verify low-sample confidence cap for 1-attempt rows
    single_attempt = [
        {
            "sub_concept": "Declaration",
            "topic": "Variables",
            "latest_score": 100.0,
            "previous_score": None,
            "average_score": 100.0,
            "attempts_count": 1,
            "repeated_mistakes": 0,
            "recommended_difficulty": "Hard",
            "status": "Strong",
        }
    ]
    capped_pred = predict_student_mastery(single_attempt)
    row = capped_pred["sub_concept_predictions"][0]
    assert row["confidence_calibrated"] is True
    assert row["ml_confidence"] <= 75.0
