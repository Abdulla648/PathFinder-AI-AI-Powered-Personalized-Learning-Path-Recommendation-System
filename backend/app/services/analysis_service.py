from typing import Tuple
from app.config import get_settings


def classify_score(score: float) -> Tuple[str, str, str]:
    """
    Rule-based sub-concept classification using configurable thresholds.
    Returns (status, recommended_difficulty, recommendation_text).
    """
    settings = get_settings()
    if score >= settings.strong_threshold:
        return (
            "Strong",
            "Hard",
            "Advanced-level practice questions.",
        )
    if score >= settings.average_threshold:
        return (
            "Average",
            "Medium",
            "Medium-level practice questions.",
        )
    return (
        "Weak",
        "Easy",
        "Revision notes and easy-level practice questions.",
    )


def recommend_next_difficulty(
    score: float,
    previous_score: float | None = None,
    current_difficulty: str = "Medium",
) -> Tuple[str, str]:
    """
    Explainable adaptive difficulty recommendation based on actual quiz results.
    Gradually increases difficulty when performance improves.
    """
    settings = get_settings()
    delta_msg = ""
    if previous_score is not None:
        diff = round(score - previous_score, 1)
        if diff > 0:
            delta_msg = f" Improved by +{diff}% compared to your previous attempt."
        elif diff < 0:
            delta_msg = f" Dropped by {diff}% compared to your previous attempt."
        else:
            delta_msg = " Score remained unchanged from your previous attempt."

    if score >= settings.strong_threshold:
        next_diff = "Hard"
        reason = (
            f"Score of {score:.1f}% meets the Strong threshold (>= {settings.strong_threshold:.0f}%)."
            f"{delta_msg} Advancing to Hard questions to challenge mastery."
        )
    elif score >= settings.average_threshold:
        # Gradual progression: if they improved significantly from Weak -> upper Average, still Medium
        next_diff = "Medium"
        reason = (
            f"Score of {score:.1f}% falls in the Average band ({settings.average_threshold:.0f}%-{settings.strong_threshold - 1:.0f}%)."
            f"{delta_msg} Recommending Medium questions to build consistency."
        )
    else:
        next_diff = "Easy"
        reason = (
            f"Score of {score:.1f}% is below {settings.average_threshold:.0f}% (Weak)."
            f"{delta_msg} Recommending Easy questions and concept revision first."
        )

    return next_diff, reason
