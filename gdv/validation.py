"""Regression-Aware Validation (RAV) module (Section 3.4)."""

from enum import Enum
from typing import List, Tuple


class ValidationDecision(str, Enum):
    ACCEPT = "accept"
    NARROW = "narrow"
    REJECT = "reject"
    DEFER = "defer"


def evaluate_candidate_edit(
    source_gain: float,
    historical_old_scores: List[float],
    historical_new_scores: List[float],
    gamma: float = 0.5,
    epsilon: float = 0.05,
) -> Tuple[ValidationDecision, float]:
    """Paired regression evaluation and revision acceptance (Eqs. 11-13)."""
    if not historical_old_scores or len(historical_old_scores) != len(historical_new_scores):
        return ValidationDecision.DEFER, 0.0

    losses = [max(0.0, old - new) for old, new in zip(historical_old_scores, historical_new_scores)]
    mean_loss = sum(losses) / len(losses)

    if source_gain < gamma:
        return ValidationDecision.REJECT, mean_loss
    if mean_loss <= epsilon:
        return ValidationDecision.ACCEPT, mean_loss
    return ValidationDecision.NARROW, mean_loss
