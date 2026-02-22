import numpy as np
from typing import List, Tuple
from security.narrative_security_guard import NarrativeWindow


def build_training_matrix(
    windows: List[NarrativeWindow]
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Converts narrative windows into ML-ready feature matrix (X)
    and labels (y).

    This is a SIMPLE baseline for hackathon purposes.
    """

    X = []
    y = []

    for w in windows:
        # -----------------------------
        # Feature vector
        # -----------------------------
        X.append([
            w.volume,
            w.avg_sentiment,
            w.unique_sources
        ])

        # -----------------------------
        # Weak-supervised labels
        # (replace later if needed)
        # -----------------------------
        if w.volume < 10:
            y.append(0)  # Genesis
        elif w.volume < 30:
            y.append(1)  # Momentum
        elif w.volume < 60:
            y.append(2)  # Saturation
        else:
            y.append(3)  # Decay

    return np.array(X), np.array(y)
