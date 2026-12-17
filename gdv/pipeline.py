"""End-to-end Reliable Skill Evolution with GDV (Algorithm 1)."""

import argparse
from typing import Callable, Dict, List, Tuple

import yaml

from .diagnosis import DiagnosisCategory, diagnose_trajectories
from .generalization import ScopeLevel, SkillRule, propose_scope
from .skill_store import SkillLibrary
from .validation import (
    HistoricalTask,
    ValidationDecision,
    evaluate_candidate_edit,
    narrow_rule_scope,
    select_affected_tasks,
)


def run_gdv_step(
    library: SkillLibrary,
    history_repo: List[HistoricalTask],
    candidate_rule: SkillRule,
    source_gain: float,
    replay_fn: Callable[[SkillLibrary, HistoricalTask], float],
    cfg: Dict,
) -> Tuple[ValidationDecision, SkillLibrary]:
    """Execute the regression-aware validation and iterative narrowing loop (Algorithm 1, Lines 15-25)."""
    rav_cfg = cfg.get("rav", {})
    budget_k = int(rav_cfg.get("validation_budget_k", 4))
    gamma = float(rav_cfg.get("min_source_gain_gamma", 0.5))
    epsilon = float(rav_cfg.get("regression_tolerance_epsilon", 0.05))
    use_cache = bool(rav_cfg.get("use_baseline_cache", True))

    current_candidate = candidate_rule
    while current_candidate is not None:
        affected = select_affected_tasks(
            history_repo=history_repo,
            edited_rule_id=current_candidate.rule_id,
            target_application=current_candidate.provenance[0] if current_candidate.provenance else "",
            state_keywords=current_candidate.condition.split()[:3],
            budget_k=budget_k,
        )
        if not affected:
            return ValidationDecision.DEFER, library

        candidate_lib = library.clone()
        candidate_lib.upsert_rule(current_candidate)

        old_scores = [
            t.cached_baseline_score if use_cache else replay_fn(library, t)
            for t in affected
        ]
        new_scores = [replay_fn(candidate_lib, t) for t in affected]

        decision, _ = evaluate_candidate_edit(
            source_gain=source_gain,
            historical_old_scores=old_scores,
            historical_new_scores=new_scores,
            gamma=gamma,
            epsilon=epsilon,
        )
        if decision == ValidationDecision.ACCEPT:
            return ValidationDecision.ACCEPT, candidate_lib
        if decision == ValidationDecision.NARROW:
            regressed_intent = next(
                (t.intent for t, o, n in zip(affected, old_scores, new_scores) if o > n),
                "contrasting_goal",
            )
            current_candidate = narrow_rule_scope(current_candidate, regressed_intent)
        else:
            return decision, library

    return ValidationDecision.REJECT, library


def main() -> None:
    parser = argparse.ArgumentParser(description="Run GDV skill evolution.")
    parser.add_argument("--config", type=str, default="configs/gdv_default.yaml")
    parser.add_argument("--benchmark", type=str, default="mobileworld")
    args = parser.parse_args()

    with open(args.config, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    print(f"[GDV] Initialized pipeline for benchmark={args.benchmark} with K={cfg['rav']['validation_budget_k']}")


if __name__ == "__main__":
    main()
