import pandas as pd
from typing import List
from security.narrative_security_guard import NarrativeWindow


def build_features(filepath: str) -> List[NarrativeWindow]:
    """
    Builds time-windowed Silver narrative features.
    """

    df = pd.read_excel(filepath)

    TEXT_COL = "Headlines"
    DATE_COL = "Time"
    SOURCE_COL = "Description"

    df[DATE_COL] = pd.to_datetime(df[DATE_COL]).dt.date

    def simple_sentiment(text: str) -> float:
        text = str(text).lower()
        if "shortage" in text or "crisis" in text:
            return -0.6
        if "demand" in text or "growth" in text:
            return 0.6
        return 0.0

    df["sentiment"] = df[TEXT_COL].apply(simple_sentiment)

    grouped = df.groupby(DATE_COL).agg(
        volume=(TEXT_COL, "count"),
        avg_sentiment=("sentiment", "mean"),
        unique_sources=(SOURCE_COL, "nunique")
    ).reset_index()

    windows = [
        NarrativeWindow(
            volume=row.volume,
            avg_sentiment=row.avg_sentiment,
            unique_sources=row.unique_sources
        )
        for _, row in grouped.iterrows()
    ]

    return windows
