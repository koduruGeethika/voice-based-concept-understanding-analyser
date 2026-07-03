"""
transcription.py
-----------------
Speech-to-text transcription using OpenAI Whisper.

This module loads a Whisper model once (cached) and exposes a simple
`transcribe_audio` function that returns both the plain transcript text
and Whisper's segment-level timing data (used later for pause analysis).
"""

import streamlit as st
from config import WHISPER_MODEL_SIZE


@st.cache_resource(show_spinner=False)
def load_whisper_model(model_size: str = WHISPER_MODEL_SIZE):
    """
    Loads and caches the Whisper model so it is only loaded once per session.
    """
    import whisper  # imported lazily so the rest of the app can run without it installed
    model = whisper.load_model(model_size)
    return model


def transcribe_audio(audio_path: str, model_size: str = WHISPER_MODEL_SIZE) -> dict:
    """
    Transcribes an audio file using Whisper.

    Args:
        audio_path: path to a local audio file (wav/mp3/m4a etc.)
        model_size: Whisper model variant to use.

    Returns:
        dict with keys:
            - "text": full transcript (str)
            - "segments": list of Whisper segments with start/end timestamps
            - "language": detected language code
    """
    model = load_whisper_model(model_size)
    result = model.transcribe(audio_path, fp16=False)

    return {
        "text": result.get("text", "").strip(),
        "segments": result.get("segments", []),
        "language": result.get("language", "unknown"),
    }


def get_word_count(transcript: str) -> int:
    """Returns the number of words in a transcript."""
    return len([w for w in transcript.strip().split() if w])
