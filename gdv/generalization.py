"""Hierarchical Knowledge Generalization (HKG) module (Section 3.2)."""

from dataclasses import dataclass, field
from enum import IntEnum
from typing import Dict, List


class ScopeLevel(IntEnum):
    TASK = 0
    APPLICATION = 1
    CROSS_APPLICATION = 2


@dataclass
class SkillRule:
    rule_id: str
    condition: str
    instruction: str
    scope: ScopeLevel = ScopeLevel.TASK
    n_pos: Dict[ScopeLevel, int] = field(default_factory=dict)
    n_neg: Dict[ScopeLevel, int] = field(default_factory=dict)
    diversity: Dict[ScopeLevel, int] = field(default_factory=dict)
    provenance: List[str] = field(default_factory=list)


def consistency(rule: SkillRule, scope: ScopeLevel) -> float:
    pos = rule.n_pos.get(scope, 0)
    neg = rule.n_neg.get(scope, 0)
    return pos / (pos + neg) if (pos + neg) > 0 else 0.0


def propose_scope(
    rule: SkillRule,
    eta_app: float = 0.80,
    eta_cross: float = 0.85,
    m_app: int = 2,
    m_cross: int = 2,
) -> ScopeLevel:
    """Evidence-guided scope assignment (Eq. 6)."""
    if (
        consistency(rule, ScopeLevel.CROSS_APPLICATION) >= eta_cross
        and rule.diversity.get(ScopeLevel.CROSS_APPLICATION, 0) >= m_cross
    ):
        return ScopeLevel.CROSS_APPLICATION
    if (
        consistency(rule, ScopeLevel.APPLICATION) >= eta_app
        and rule.diversity.get(ScopeLevel.APPLICATION, 0) >= m_app
    ):
        return ScopeLevel.APPLICATION
    return ScopeLevel.TASK
