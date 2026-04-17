# app/src/scorer.py


def get_match_label(score: float) -> str:
    """
    Converts numeric match score into a human-readable label.
    """

    if score >= 90:
        return "🔥 Excellent Match"
    elif score >= 75:
        return "✅ Good Match"
    elif score >= 60:
        return "⚖️ Moderate Match"
    else:
        return "❌ Low Match"


def normalize_score(score: float) -> float:
    """
    Ensures score is within 0–100 range.
    Useful as a safety check before displaying.
    """

    score = float(score)

    if score < 0:
        return 0.0
    elif score > 100:
        return 100.0
    return round(score, 2)


def get_progress_value(score: float) -> float:
    """
    Converts percentage score (0–100) into Streamlit progress value (0–1).
    Also ensures it's a proper Python float.
    """

    score = normalize_score(score)
    return float(score / 100)


def generate_insight(score: float, missing_keywords: list) -> str:
    """
    Generates a short human-readable insight for the candidate.
    """

    score = normalize_score(score)

    if score >= 85:
        return "Strong alignment with the job description. Profile looks highly relevant."

    elif score >= 70:
        if missing_keywords:
            return f"Good match, but could improve in: {', '.join(missing_keywords[:3])}"
        return "Good match with decent alignment to required skills."

    elif score >= 50:
        return "Moderate fit. Candidate may need upskilling in key areas."

    else:
        return "Low alignment. Significant skill gaps detected for this role."