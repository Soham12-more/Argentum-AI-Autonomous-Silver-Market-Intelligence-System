from dataclasses import dataclass
from typing import List, Callable
import math

# ============================
# Data Structures
# ============================

@dataclass
class NarrativeWindow:
    """
    Aggregated Silver narrative behavior for one time window.
    """
    volume: float
    avg_sentiment: float
    unique_sources: float


@dataclass
class SecurityResult:
    """
    Result of narrative integrity verification.
    """
    status: str              # VERIFIED / QUARANTINED
    reasons: List[str]


# ============================
# Narrative Security Guard
# ============================

class NarrativeSecurityGuard:
    """
    Guards Silver market narratives against hype,
    bot amplification, and coordinated manipulation.
    """

    @staticmethod
    def cross_check(windows: List[NarrativeWindow]) -> SecurityResult:

        # Safety check
        if len(windows) < 3:
            return SecurityResult(
                "INSUFFICIENT_DATA",
                ["WINDOW_COUNT_TOO_LOW"]
            )

        flags = []

        # ---- 1. Temporal Stability (Anti Pump & Dump) ----
        mean_volume = NarrativeSecurityGuard._mean(
            windows, lambda w: w.volume
        )
        std_volume = NarrativeSecurityGuard._std(
            windows, lambda w: w.volume, mean_volume
        )

        if std_volume > 2 * mean_volume:
            flags.append("TEMPORAL_INSTABILITY")

        # ---- 2. Sentiment Coherence (Anti Chaos) ----
        mean_sentiment = NarrativeSecurityGuard._mean(
            windows, lambda w: w.avg_sentiment
        )
        std_sentiment = NarrativeSecurityGuard._std(
            windows, lambda w: w.avg_sentiment, mean_sentiment
        )

        if std_sentiment > 0.6:
            flags.append("SENTIMENT_CHAOS")

        # ---- 3. Source Diversity (Anti Bot) ----
        mean_sources = NarrativeSecurityGuard._mean(
            windows, lambda w: w.unique_sources
        )

        if (mean_sources / mean_volume) < 0.3:
            flags.append("LOW_SOURCE_DIVERSITY")

        # ---- Final Decision ----
        if len(flags) >= 2:
            return SecurityResult("QUARANTINED", flags)

        return SecurityResult("VERIFIED", flags)

    # ------------------------
    # Helper Methods
    # ------------------------

    @staticmethod
    def _mean(
        windows: List[NarrativeWindow],
        extractor: Callable[[NarrativeWindow], float]
    ) -> float:
        return sum(extractor(w) for w in windows) / len(windows)

    @staticmethod
    def _std(
        windows: List[NarrativeWindow],
        extractor: Callable[[NarrativeWindow], float],
        mean: float
    ) -> float:
        variance = sum(
            (extractor(w) - mean) ** 2 for w in windows
        ) / len(windows)

        return math.sqrt(variance)
