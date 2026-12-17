"""Regression-Aware Validation (RAV) module (Section 3.4)."""

from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Optional, Tuple

from .generalization import ScopeLevel, SkillRule


class ValidationDecision(str, Enum):
    ACCEPT = "accept"
    NARROW = "narrow"
    REJECT = "reject"
    DEFER = "defer"


@dataclass
class HistoricalTask:
    task_id: str
    application: str
    state_signature: str
    intent: str
    invoked_rules: List[str]
    cached_baseline_score: float = 1.0


def select_affected_tasks(
    history_repo: List[HistoricalTask],
    edited_rule_id: str,
    target_application: str,
    state_keywords: List[str],
    budget_k: int = 4,
) -> List[HistoricalTask]:
    """Screen B+ for historical tasks exposed to candidate edit delta (Eq. 10)."""
    exposed: List[HistoricalTask] = []
    for task in history_repo:
        invoked = edited_rule_id in task.invoked_rules
        state_overlap = any(kw.lower() in task.state_signature.lower() for kw in state_keywords)
        if invoked or (task.application == target_application and state_overlap):
            exposed.append(task)
    return exposed[:budget_k]


def narrow_rule_scope(rule: SkillRule, regressed_intent: str) -> Optional[SkillRule]:
    """Restrict rule scope or condition when regressions exceed epsilon."""
    if rule.scope == ScopeLevel.TASK:
        return None
    narrowed_scope = ScopeLevel(int(rule.scope) - 1)
    updated_cond = f"{rule.condition}; exclude intent: {regressed_intent}"
    return SkillRule(
        rule_id=rule.rule_id,
        condition=updated_cond,
        instruction=rule.instruction,
        scope=narrowed_scope,
        n_pos=dict(rule.n_pos),
        n_neg=dict(rule.n_neg),
        diversity=dict(rule.diversity),
        provenance=list(rule.provenance),
    )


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
