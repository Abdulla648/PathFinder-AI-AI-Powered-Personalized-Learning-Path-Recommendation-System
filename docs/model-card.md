# Model Card — Student Sub-Concept Mastery Predictor (`RandomForestClassifier`)

## 1. Model Overview
- **Model Type**: `Pipeline([("scaler", StandardScaler()), ("clf", RandomForestClassifier(n_estimators=120, max_depth=10, min_samples_split=4, random_state=42))])`
- **Target Variable**: `mastery_tier`
  - `0`: `Needs Support`
  - `1`: `Developing`
  - `2`: `Proficient`
- **Training Script**: [train_model.py](file:///c:/Users/ASUS/Downloads/PROJECT_5/ml/train_model.py)
- **Inference Module**: [predictor.py](file:///c:/Users/ASUS/Downloads/PROJECT_5/ml/predictor.py)

## 2. Input Features
| Feature | Description | Range / Encoding |
|---|---|---|
| `latest_score` | Most recent sub-concept quiz score (%) | `0.0 – 100.0` |
| `average_score` | Cumulative average accuracy (%) | `0.0 – 100.0` |
| `score_delta` | `latest_score - previous_score` | `-50.0 – +50.0` (`0.0` on 1st attempt) |
| `attempts_count` | Number of quiz attempts on this sub-concept | `>= 1` |
| `repeated_mistakes` | Wrong answers accumulated across reattempts | `>= 0` |
| `difficulty_level_encoded` | Current recommended difficulty | `0 = Easy`, `1 = Medium`, `2 = Hard` |

## 3. Training & Evaluation Notes
- Trained on **960** synthetic student-performance vectors and evaluated on **240** held-out test samples (`train_test_split(..., test_size=0.2, stratify=y, random_state=42)`).
- Observed test accuracy: **89.17%** (saved in `ml/artifacts/metrics.json`).
- Outputs per-sub-concept `ml_predicted_tier`, `readiness_index` (`0*p0 + 55*p1 + 100*p2`), calibrated `ml_confidence`, and 1–2 concise `reason_tags` (e.g., `Low accuracy (35%)`, `Repeated mistakes (3)`, `Negative delta (-10%)`).

## 4. Confidence Calibration & Low-Sample Guardrails
- **Low-Sample Confidence Cap**: Single-attempt rows (`attempts_count <= 1`) are capped at **75.0%** confidence (`confidence_calibrated = true`), and 2-attempt rows are capped at **88.0%**, preventing the Random Forest from reporting uniform 95–100% confidence on a single short quiz.

## 5. Dataset & Cold-Start Limitations (Honest Caveats)
1. **Synthetic Training Data**: Because no historical institutional student dataset was provided, the classifier is trained on a synthetic, noisy educational distribution (`generate_training_dataset()`). It is intended as a structured prototype and should be retrained on real anonymized student attempt logs before production deployment.
2. **Cold-Start Behavior**: Before a student completes any quiz, no performance vectors exist; the system falls back to a starter diagnostic roadmap and `0.0%` readiness until at least one quiz is submitted.
3. **Separation from Rule-Based Grading**: Quiz pass/fail thresholds (`>= 80%` Strong, `50–79%` Average, `< 50%` Weak) and adaptive difficulty rules are deterministic and handled separately in [analysis_service.py](file:///c:/Users/ASUS/Downloads/PROJECT_5/backend/app/services/analysis_service.py).

## 6. v1.2 Release Freeze Note
- Model architecture, feature vector (`6` features), synthetic training pipeline (`ml/train_model.py`), low-sample confidence capping (`75%` for 1 attempt, `88%` for 2 attempts), and `reason_tags` remain unchanged and frozen for v1.2. No further core ML refactors are planned.
