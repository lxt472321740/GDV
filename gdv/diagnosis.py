"""Multi-Trajectory Failure Diagnosis (MTFD) module (Section 3.3)."""

from dataclasses import dataclass
from enum import Enum
from typing import Any, Dict, List, Optional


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


def diagnose_trajectories(
    instruction: str,
    observable_history: List[Dict[str, Any]],
    version_diffs: List[Dict[str, Any]],
) -> DiagnosisResult:
    """Interface for two-pass revision-aware trajectory diagnosis (Eq. 9)."""
    if len(observable_history) < 2:
        return DiagnosisResult(
            failure_step=-1,
            implicated_rule_id=None,
            evidence="Provisional attribution on first attempt without prior version diff.",
            category=DiagnosisCategory.UNRESOLVED,
        )
    raise NotImplementedError("Connect to VLM backend for full trajectory diagnosis.")
