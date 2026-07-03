"""
semantic_analysis.py
---------------------
Semantic similarity and conceptual coverage analysis using Sentence-BERT.

Compares a user's spoken explanation (transcribed text) against a
predefined reference definition for a chosen concept, and identifies
which expected key points were covered or missed.
"""

import streamlit as st
from config import SBERT_MODEL_NAME, REFERENCE_CONCEPTS


@st.cache_resource(show_spinner=False)
def load_sbert_model(model_name: str = SBERT_MODEL_NAME):
    """Loads and caches the Sentence-BERT model."""
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(model_name)


def compute_semantic_similarity(user_text: str, reference_text: str) -> float:
    """
    Computes cosine similarity between the user's explanation and the
    reference definition, scaled to a 0-100 score.
    """
    from sentence_transformers import util

    model = load_sbert_model()
    embeddings = model.encode([user_text, reference_text], convert_to_tensor=True)
    similarity = util.cos_sim(embeddings[0], embeddings[1]).item()

    # cosine similarity is typically in [-1, 1]; clip and rescale to 0-100
    similarity = max(0.0, min(1.0, similarity))
    return round(similarity * 100, 2)


def analyze_key_point_coverage(user_text: str, concept: str) -> dict:
    """
    Determines which key points of a concept were covered vs missed by
    comparing the user's transcript against each key point phrase using
    semantic similarity (rather than exact keyword matching).

    Returns:
        dict with "covered" (list) and "missed" (list) of key points.
    """
    from sentence_transformers import util

    model = load_sbert_model()
    concept_data = REFERENCE_CONCEPTS.get(concept, {})
    key_points = concept_data.get("key_points", [])

    if not key_points:
        return {"covered": [], "missed": []}

    user_embedding = model.encode(user_text, convert_to_tensor=True)
    point_embeddings = model.encode(key_points, convert_to_tensor=True)

    similarities = util.cos_sim(user_embedding, point_embeddings)[0]

    covered, missed = [], []
    for point, score in zip(key_points, similarities):
        if score.item() >= 0.35:  # empirically reasonable threshold for topical coverage
            covered.append(point)
        else:
            missed.append(point)

    return {"covered": covered, "missed": missed}


def evaluate_concept_understanding(user_text: str, concept: str) -> dict:
    """
    Full semantic evaluation pipeline for a given concept.

    Returns:
        dict with:
            - semantic_score (0-100)
            - covered_points (list)
            - missed_points (list)
            - reference_definition (str)
    """
    concept_data = REFERENCE_CONCEPTS.get(concept)
    if concept_data is None:
        raise ValueError(f"Unknown concept: {concept}")

    reference_text = concept_data["definition"]
    semantic_score = compute_semantic_similarity(user_text, reference_text)
    coverage = analyze_key_point_coverage(user_text, concept)

    return {
        "semantic_score": semantic_score,
        "covered_points": coverage["covered"],
        "missed_points": coverage["missed"],
        "reference_definition": reference_text,
    }
