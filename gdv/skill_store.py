"""Structured skill package store, snapshots, and rule-level diffing (Section 3.2-3.3)."""

import copy
import json
from dataclasses import asdict
from pathlib import Path
from typing import Any, Dict, List, Optional

from .generalization import ScopeLevel, SkillRule


class SkillLibrary:
    """Manages structured GUI skill packages and versioned snapshots."""

    def __init__(self, rules: Optional[Dict[str, SkillRule]] = None) -> None:
        self.rules: Dict[str, SkillRule] = rules or {}
        self.version: int = 1

    def clone(self) -> "SkillLibrary":
        cloned = SkillLibrary(copy.deepcopy(self.rules))
        cloned.version = self.version
        return cloned

    def snapshot(self) -> Dict[str, Dict[str, Any]]:
        """Serialize current rules for revision-aware trajectory alignment."""
        snap: Dict[str, Dict[str, Any]] = {}
        for rid, rule in self.rules.items():
            snap[rid] = {
                "rule_id": rule.rule_id,
                "condition": rule.condition,
                "instruction": rule.instruction,
                "scope": int(rule.scope),
            }
        return snap

    @staticmethod
    def diff_snapshots(
        prev_snap: Dict[str, Dict[str, Any]],
        curr_snap: Dict[str, Dict[str, Any]],
    ) -> Dict[str, List[Dict[str, Any]]]:
        """Compute rule-level additions, deletions, and replacements (Eq. 8)."""
        added, deleted, modified = [], [], []
        prev_keys, curr_keys = set(prev_snap.keys()), set(curr_snap.keys())

        for rid in sorted(curr_keys - prev_keys):
            added.append(curr_snap[rid])
        for rid in sorted(prev_keys - curr_keys):
            deleted.append(prev_snap[rid])
        for rid in sorted(prev_keys & curr_keys):
            if prev_snap[rid] != curr_snap[rid]:
                modified.append({"rule_id": rid, "before": prev_snap[rid], "after": curr_snap[rid]})

        return {"added": added, "deleted": deleted, "modified": modified}

    def retrieve(
        self,
        task_id: str,
        application: str,
        state_text: str,
        intent_text: str,
    ) -> List[SkillRule]:
        """Context-conditioned retrieval sorted from narrowest to broadest scope."""
        matched: List[SkillRule] = []
        query = f"{state_text} {intent_text}".lower()
        for rule in self.rules.values():
            if rule.scope == ScopeLevel.TASK and task_id not in rule.provenance:
                continue
            cond_tokens = [t for t in rule.condition.lower().split() if len(t) > 3]
            if not cond_tokens or any(tok in query for tok in cond_tokens):
                matched.append(rule)
        matched.sort(key=lambda r: int(r.scope))
        return matched

    def upsert_rule(self, rule: SkillRule) -> None:
        self.rules[rule.rule_id] = copy.deepcopy(rule)
        self.version += 1

    def save_package(self, package_dir: Path, package_id: str, applications: List[str]) -> None:
        """Persist library as a structured skill package (Appendix C)."""
        package_dir.mkdir(parents=True, exist_ok=True)
        meta = {
            "package_id": package_id,
            "applications": applications,
            "version": f"v{self.version}",
            "num_rules": len(self.rules),
        }
        (package_dir / "meta_info.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")

        plan_lines = [json.dumps(asdict(r), default=int) for r in self.rules.values()]
        (package_dir / "plan.md").write_text("\n".join(plan_lines) + "\n", encoding="utf-8")
        (package_dir / "backup.md").write_text("# Alternative localization strategies\n", encoding="utf-8")
        (package_dir / "recover.md").write_text("# Error recovery branches\n", encoding="utf-8")
