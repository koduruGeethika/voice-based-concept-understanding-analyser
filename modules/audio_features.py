"""
audio_features.py
------------------
Audio signal processing and fluency analysis using Librosa.

Extracts:
    - RMS energy (signal loudness / vocal energy over time)
    - Pause ratio (proportion of audio classified as silence)
    - Filler word statistics (from the transcript text)
    - Speaking rate (words per minute)
"""

import re
import numpy as np
import librosa
from config import FILLER_WORDS


def load_audio(audio_path: str, sr: int = 16000):
    """Loads an audio file as a mono waveform at the given sample rate."""
    y, sample_rate = librosa.load(audio_path, sr=sr, mono=True)
    return y, sample_rate


def compute_rms_energy(y: np.ndarray) -> dict:
    """
    Computes RMS (root-mean-square) energy of the waveform, used as a
    proxy for vocal loudness/confidence.
    """
    rms = librosa.feature.rms(y=y)[0]
    return {
        "mean_rms": float(np.mean(rms)),
        "std_rms": float(np.std(rms)),
        "rms_series": rms.tolist(),
    }


def compute_pause_ratio(y: np.ndarray, sr: int, top_db: int = 30) -> dict:
    """
    Estimates the proportion of the recording that is silence/pause using
    librosa's silence-split utility.

    Returns:
        dict with pause_ratio (0-1), total_duration (s), voiced_duration (s)
    """
    intervals = librosa.effects.split(y, top_db=top_db)
    total_duration = len(y) / sr

    voiced_duration = sum((end - start) for start, end in intervals) / sr
    pause_duration = max(total_duration - voiced_duration, 0)
    pause_ratio = pause_duration / total_duration if total_duration > 0 else 0

    return {
        "pause_ratio": round(pause_ratio, 4),
        "total_duration": round(total_duration, 2),
        "voiced_duration": round(voiced_duration, 2),
        "pause_duration": round(pause_duration, 2),
    }


def analyze_filler_words(transcript: str) -> dict:
    """
    Counts filler word occurrences in the transcript and computes the
    filler word ratio relative to total word count.
    """
    text = transcript.lower()
    words = re.findall(r"\b[\w']+\b", text)
    total_words = max(len(words), 1)

    filler_counts = {}
    for filler in FILLER_WORDS:
        # multi-word fillers like "you know" need substring counting
        if " " in filler:
            count = text.count(filler)
        else:
            count = len(re.findall(rf"\b{re.escape(filler)}\b", text))
        if count > 0:
            filler_counts[filler] = count

    total_fillers = sum(filler_counts.values())
    filler_ratio = round(total_fillers / total_words, 4)

    return {
        "filler_counts": filler_counts,
        "total_fillers": total_fillers,
        "total_words": total_words,
        "filler_ratio": filler_ratio,
    }


def compute_speaking_rate(transcript: str, duration_seconds: float) -> float:
    """Computes speaking rate in words per minute (WPM)."""
    word_count = len(re.findall(r"\b[\w']+\b", transcript))
    if duration_seconds <= 0:
        return 0.0
    return round((word_count / duration_seconds) * 60, 1)


def full_audio_analysis(audio_path: str, transcript: str) -> dict:
    """
    Runs the complete fluency/audio analysis pipeline and returns a
    consolidated dictionary of all metrics.
    """
    y, sr = load_audio(audio_path)

    rms_data = compute_rms_energy(y)
    pause_data = compute_pause_ratio(y, sr)
    filler_data = analyze_filler_words(transcript)
    wpm = compute_speaking_rate(transcript, pause_data["total_duration"])

    return {
        "waveform": y,
        "sample_rate": sr,
        "rms": rms_data,
        "pause": pause_data,
        "fillers": filler_data,
        "speaking_rate_wpm": wpm,
    }
