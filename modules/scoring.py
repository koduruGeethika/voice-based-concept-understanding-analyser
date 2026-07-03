"""
scoring.py
----------
Combines semantic understanding scores with speech fluency metrics to
produce a final conceptual understanding score and qualitative feedback.
"""

from config import (
    SEMANTIC_WEIGHT,
    FLUENCY_WEIGHT,
    UNDERSTANDING_THRESHOLDS,
    FILLER_RATIO_GOOD,
    FILLER_RATIO_OK,
    PAUSE_RATIO_GOOD,
    PAUSE_RATIO_OK,
)


def compute_fluency_score(filler_ratio: float, pause_ratio: float) -> float:
    """
    Converts filler-word ratio and pause ratio into a single 0-100
    fluency score. Lower filler/pause ratios yield higher scores.
    """
    # Filler sub-score
    if filler_ratio <= FILLER_RATIO_GOOD:
        filler_score = 100
    elif filler_ratio <= FILLER_RATIO_OK:
        filler_score = 70
    else:
        # linearly decay beyond the "ok" threshold, floor at 20
        filler_score = max(20, 70 - (filler_ratio - FILLER_RATIO_OK) * 300)

    # Pause sub-score
    if pause_ratio <= PAUSE_RATIO_GOOD:
        pause_score = 100
    elif pause_ratio <= PAUSE_RATIO_OK:
        pause_score = 70
    else:
        pause_score = max(20, 70 - (pause_ratio - PAUSE_RATIO_OK) * 150)

    fluency_score = (filler_score * 0.5) + (pause_score * 0.5)
    return round(fluency_score, 2)


def compute_final_score(semantic_score: float, fluency_score: float) -> float:
    """Weighted combination of semantic and fluency scores."""
    final = (semantic_score * SEMANTIC_WEIGHT) + (fluency_score * FLUENCY_WEIGHT)
    return round(final, 2)


def classify_understanding(final_score: float) -> str:
    """Maps a final score to a qualitative understanding label."""
    if final_score >= UNDERSTANDING_THRESHOLDS["Strong Understanding"]:
        return "Strong Understanding"
    elif final_score >= UNDERSTANDING_THRESHOLDS["Moderate Understanding"]:
        return "Moderate Understanding"
    else:
        return "Poor Understanding"


def generate_feedback(
    label: str,
    covered_points: list,
    missed_points: list,
    filler_ratio: float,
    pause_ratio: float,
    speaking_rate_wpm: float,
) -> list:
    """
    Generates structured, human-readable feedback bullet points based on
    the evaluation results.
    """
    feedback = []

    # Conceptual feedback
    if label == "Strong Understanding":
        feedback.append("✅ You demonstrated a strong grasp of the core concept.")
    elif label == "Moderate Understanding":
        feedback.append("🟡 You showed a reasonable understanding, but some depth was missing.")
    else:
        feedback.append("🔴 Your explanation deviated significantly from the expected concept.")

    if covered_points:
        feedback.append(f"You correctly addressed: {', '.join(covered_points)}.")
    if missed_points:
        feedback.append(f"Consider covering these points next time: {', '.join(missed_points)}.")

    # Fluency feedback
    if filler_ratio <= FILLER_RATIO_GOOD:
        feedback.append("🗣️ Great job minimizing filler words — your speech sounded confident.")
    elif filler_ratio <= FILLER_RATIO_OK:
        feedback.append("🗣️ You used a moderate number of filler words; try to reduce them further.")
    else:
        feedback.append("🗣️ High filler word usage detected — practice pausing silently instead of using fillers.")

    if pause_ratio <= PAUSE_RATIO_GOOD:
        feedback.append("⏱️ Your pacing was smooth with minimal unnecessary pauses.")
    elif pause_ratio <= PAUSE_RATIO_OK:
        feedback.append("⏱️ Some noticeable pauses were detected; work on maintaining a steady flow.")
    else:
        feedback.append("⏱️ Long or frequent pauses detected — this may indicate hesitation or uncertainty.")

    # Speaking rate feedback
    if speaking_rate_wpm < 100:
        feedback.append(f"🐢 Speaking rate was slow (~{speaking_rate_wpm} WPM); try to speak a bit more fluidly.")
    elif speaking_rate_wpm > 170:
        feedback.append(f"🐇 Speaking rate was fast (~{speaking_rate_wpm} WPM); slowing down may improve clarity.")
    else:
        feedback.append(f"👍 Speaking rate was well-paced (~{speaking_rate_wpm} WPM).")

    return feedback


def evaluate_full_response(semantic_result: dict, audio_result: dict) -> dict:
    """
    Orchestrates the complete scoring pipeline, combining semantic and
    fluency analysis into a final report-ready dictionary.
    """
    semantic_score = semantic_result["semantic_score"]
    filler_ratio = audio_result["fillers"]["filler_ratio"]
    pause_ratio = audio_result["pause"]["pause_ratio"]
    speaking_rate = audio_result["speaking_rate_wpm"]

    fluency_score = compute_fluency_score(filler_ratio, pause_ratio)
    final_score = compute_final_score(semantic_score, fluency_score)
    label = classify_understanding(final_score)

    feedback = generate_feedback(
        label=label,
        covered_points=semantic_result["covered_points"],
        missed_points=semantic_result["missed_points"],
        filler_ratio=filler_ratio,
        pause_ratio=pause_ratio,
        speaking_rate_wpm=speaking_rate,
    )

    return {
        "semantic_score": semantic_score,
        "fluency_score": fluency_score,
        "final_score": final_score,
        "understanding_label": label,
        "feedback": feedback,
    }
