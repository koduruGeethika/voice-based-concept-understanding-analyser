"""
config.py
---------
Central configuration for the Voice-Based Concept Understanding Analyser (VBCUA).
Holds reference concepts, scoring thresholds, and app-wide constants.
"""

import os

# ----------------------------------------------------------------------
# Paths
# ----------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
TEMP_DIR = os.path.join(BASE_DIR, "temp")

os.makedirs(ASSETS_DIR, exist_ok=True)
os.makedirs(REPORTS_DIR, exist_ok=True)
os.makedirs(TEMP_DIR, exist_ok=True)

# ----------------------------------------------------------------------
# Whisper / Speech-to-Text
# ----------------------------------------------------------------------
WHISPER_MODEL_SIZE = "base"  # options: tiny, base, small, medium, large

# ----------------------------------------------------------------------
# Sentence-BERT / Semantic Similarity
# ----------------------------------------------------------------------
SBERT_MODEL_NAME = "all-MiniLM-L6-v2"

# ----------------------------------------------------------------------
# Reference concepts used for semantic comparison.
# Each concept has a canonical definition and a set of key points that
# a strong explanation is expected to touch upon.
# ----------------------------------------------------------------------
REFERENCE_CONCEPTS = {
    "Machine Learning": {
        "definition": (
            "Machine learning is a branch of artificial intelligence where "
            "systems learn patterns from data and improve their performance "
            "on a task without being explicitly programmed. It involves "
            "training models on data, validating them, and using them to "
            "make predictions or decisions on new, unseen data."
        ),
        "key_points": [
            "learning from data",
            "training and testing models",
            "making predictions",
            "improving with experience",
            "supervised and unsupervised learning",
            "algorithms and models",
        ],
    },
    "Cloud Computing": {
        "definition": (
            "Cloud computing is the on-demand delivery of computing resources "
            "such as servers, storage, databases, networking, and software "
            "over the internet, typically on a pay-as-you-go basis, enabling "
            "scalability, flexibility, and remote access without owning "
            "physical infrastructure."
        ),
        "key_points": [
            "on-demand resources",
            "delivered over the internet",
            "scalability",
            "pay as you go",
            "no physical infrastructure",
            "storage and computing power",
        ],
    },
    "Blockchain": {
        "definition": (
            "Blockchain is a distributed, decentralized digital ledger that "
            "records transactions across many computers so that the "
            "recorded data cannot be altered retroactively, ensuring "
            "transparency, security, and trust without a central authority."
        ),
        "key_points": [
            "distributed ledger",
            "decentralization",
            "immutability",
            "transparency",
            "cryptographic security",
            "no central authority",
        ],
    },
    "Artificial Intelligence": {
        "definition": (
            "Artificial intelligence is the field of computer science "
            "focused on building systems capable of performing tasks that "
            "typically require human intelligence, such as reasoning, "
            "learning, perception, and decision-making."
        ),
        "key_points": [
            "simulating human intelligence",
            "reasoning and decision making",
            "learning from experience",
            "perception",
            "problem solving",
        ],
    },
    "Data Structures": {
        "definition": (
            "Data structures are specialized formats for organizing, "
            "storing, and managing data efficiently, enabling operations "
            "such as insertion, deletion, searching, and traversal, with "
            "examples including arrays, linked lists, trees, and graphs."
        ),
        "key_points": [
            "organizing data",
            "efficient storage",
            "insertion and deletion",
            "searching and traversal",
            "arrays, lists, trees, graphs",
        ],
    },
}

# ----------------------------------------------------------------------
# Filler words tracked during fluency analysis
# ----------------------------------------------------------------------
FILLER_WORDS = [
    "um", "umm", "uh", "uhh", "like", "you know", "so", "actually",
    "basically", "literally", "right", "i mean", "hmm", "well",
]

# ----------------------------------------------------------------------
# Scoring weights and thresholds
# ----------------------------------------------------------------------
# Final Score = (SEMANTIC_WEIGHT * semantic_score) + (FLUENCY_WEIGHT * fluency_score)
SEMANTIC_WEIGHT = 0.7
FLUENCY_WEIGHT = 0.3

UNDERSTANDING_THRESHOLDS = {
    "Strong Understanding": 75,
    "Moderate Understanding": 50,
    "Poor Understanding": 0,
}

# Fluency sub-metric thresholds (used for qualitative labels)
FILLER_RATIO_GOOD = 0.03   # <= 3% of words are fillers -> good
FILLER_RATIO_OK = 0.07     # <= 7% -> moderate
PAUSE_RATIO_GOOD = 0.15
PAUSE_RATIO_OK = 0.30

APP_TITLE = "🎙️ Voice-Based Concept Understanding Analyser (VBCUA)"
APP_ICON = "🎙️"
