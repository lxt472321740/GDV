"""Multi-Trajectory Failure Diagnosis (MTFD) module (Section 3.3)."""

import json
from dataclasses import dataclass
from enum import Enum
from typing import Any, Callable, Dict, List, Optional

from .prompts import DIAGNOSIS_SYSTEM_PROMPT, build_diagnosis_prompt


class DiagnosisCategory(str, Enum):
    PROCEDURAL_DEFECT = "procedural_defect"
    NON_ADHERENCE = "non_adherence"
    TRANSIENT_DISRUPTION = "transient_disruption"
    UNRESOLVED = "unresolved"


@dataclass
class DiagnosisResult:
    failure_step: int
    implicated_rule_id: Optional[str]
    evidence: str
    category: DiagnosisCategory


def parse_diagnosis_json(raw_text: str) -> DiagnosisResult:
    """Parse structured JSON output from the diagnostic VLM policy."""
    data = json.loads(raw_text)
    cat_str = data.get("category", "unresolved")
    try:
        category = DiagnosisCategory(cat_str)
    except ValueError:
        category = DiagnosisCategory.UNRESOLVED
    return DiagnosisResult(
        failure_step=int(data.get("failure_step", -1)),
        implicated_rule_id=data.get("implicated_rule_id"),
        evidence=str(data.get("evidence", "")),
        category=category,
    )


def diagnose_trajectories(
    instruction: str,
    observable_history: List[Dict[str, Any]],
    version_diffs: List[Dict[str, Any]],
    vlm_fn: Optional[Callable[[str, str], str]] = None,
) -> DiagnosisResult:
    """Two-pass revision-aware trajectory diagnosis (Eq. 9).

    If `vlm_fn` is provided, invokes the VLM backend with Appendix G prompts.
    Otherwise falls back to deterministic rule-adherence heuristics for local testing.
    """
    if len(observable_history) < 2 and vlm_fn is None:
        return DiagnosisResult(
            failure_step=-1,
            implicated_rule_id=None,
            evidence="Provisional attribution on first attempt without prior version diff.",
            category=DiagnosisCategory.UNRESOLVED,
        )

    if vlm_fn is not None:
        user_prompt = build_diagnosis_prompt(
            instruction,
            json.dumps(observable_history, ensure_ascii=False),
            json.dumps(version_diffs, ensure_ascii=False),
        )
        return parse_diagnosis_json(vlm_fn(DIAGNOSIS_SYSTEM_PROMPT, user_prompt))

    # Deterministic heuristic fallback for unit tests / offline replay
    latest = observable_history[-1]
    if latest.get("transient_overlay", False):
        return DiagnosisResult(
            failure_step=int(latest.get("failure_step", 0)),
            implicated_rule_id=latest.get("rule_id"),
            evidence="Observed transient UI overlay obstructing prescribed action.",
            category=DiagnosisCategory.TRANSIENT_DISRUPTION,
        )
    if not latest.get("followed_rule", True):
        return DiagnosisResult(
            failure_step=int(latest.get("failure_step", 0)),
            implicated_rule_id=latest.get("rule_id"),
            evidence="Agent skipped an applicable retrieved instruction.",
            category=DiagnosisCategory.NON_ADHERENCE,
        )
    return DiagnosisResult(
        failure_step=int(latest.get("failure_step", 0)),
        implicated_rule_id=latest.get("rule_id"),
        evidence="Repeated transition mismatch across attempts after following rule.",
        category=DiagnosisCategory.PROCEDURAL_DEFECT,
    )
