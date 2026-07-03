"""
visualization.py
-----------------
Waveform and audio-metric visualizations using Matplotlib.
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")  # headless backend, safe for Streamlit + PDF export
import matplotlib.pyplot as plt
import librosa.display


def plot_waveform(y: np.ndarray, sr: int, save_path: str = None):
    """
    Plots the audio waveform. Returns the matplotlib figure and optionally
    saves it to disk (used later for PDF embedding).
    """
    fig, ax = plt.subplots(figsize=(10, 3))
    librosa.display.waveshow(y, sr=sr, ax=ax, color="#4C6EF5")
    ax.set_title("Waveform")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Amplitude")
    fig.tight_layout()

    if save_path:
        fig.savefig(save_path, dpi=150)

    return fig


def plot_rms_energy(rms_series: list, sr: int, hop_length: int = 512, save_path: str = None):
    """Plots RMS energy over time."""
    rms = np.array(rms_series)
    frames = range(len(rms))
    times = librosa.frames_to_time(frames, sr=sr, hop_length=hop_length)

    fig, ax = plt.subplots(figsize=(10, 2.5))
    ax.plot(times, rms, color="#F76707")
    ax.set_title("RMS Energy Over Time")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Energy")
    fig.tight_layout()

    if save_path:
        fig.savefig(save_path, dpi=150)

    return fig


def plot_score_breakdown(semantic_score: float, fluency_score: float, final_score: float, save_path: str = None):
    """Bar chart comparing semantic, fluency, and final scores."""
    labels = ["Semantic\nUnderstanding", "Speech\nFluency", "Final\nScore"]
    values = [semantic_score, fluency_score, final_score]
    colors = ["#4C6EF5", "#F76707", "#2F9E44"]

    fig, ax = plt.subplots(figsize=(6, 4))
    bars = ax.bar(labels, values, color=colors)
    ax.set_ylim(0, 100)
    ax.set_ylabel("Score (0-100)")
    ax.set_title("Score Breakdown")

    for bar, value in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2, value + 2, f"{value:.1f}",
                 ha="center", va="bottom", fontsize=9)

    fig.tight_layout()

    if save_path:
        fig.savefig(save_path, dpi=150)

    return fig
