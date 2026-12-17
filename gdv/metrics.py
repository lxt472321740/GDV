"""Evaluation metrics for GDV (Section 4.1, Eqs. 14-17)."""

from typing import Sequence


def compute_sr(outcomes: Sequence[bool]) -> float:
    """Task Success Rate (Eq. 14)."""
    return 100.0 * sum(1 for x in outcomes if x) / len(outcomes) if outcomes else 0.0


def compute_tsr(first_attempt_outcomes: Sequence[bool]) -> float:
    """Transfer Success Rate on unseen related tasks with frozen library (Eq. 15)."""
    return compute_sr(first_attempt_outcomes)


def compute_rr(old_outcomes: Sequence[bool], new_outcomes: Sequence[bool]) -> float:
    """Regression Rate on held-out previously successful tasks (Eq. 16)."""
    if not old_outcomes or len(old_outcomes) != len(new_outcomes):
        return 0.0
    regressed = sum(1 for old, new in zip(old_outcomes, new_outcomes) if old and not new)
    return 100.0 * regressed / len(old_outcomes)


def compute_faa(predicted: Sequence[str], gold: Sequence[str]) -> float:
    """Failure Attribution Accuracy against human annotations (Eq. 17)."""
    if not predicted or len(predicted) != len(gold):
        return 0.0
    correct = sum(1 for p, g in zip(predicted, gold) if p == g)
    return 100.0 * correct / len(predicted)
