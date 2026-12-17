"""Unit tests for GDV core modules (HKG, MTFD, RAV, SkillLibrary, Metrics, Algorithm 1)."""

import unittest

from gdv.diagnosis import DiagnosisCategory, diagnose_trajectories
from gdv.generalization import ScopeLevel, SkillRule, propose_scope
from gdv.metrics import compute_faa, compute_rr, compute_sr, compute_tsr
from gdv.pipeline import run_gdv_step
from gdv.skill_store import SkillLibrary
from gdv.validation import HistoricalTask, ValidationDecision, evaluate_candidate_edit


class TestGDVCore(unittest.TestCase):
    def test_hkg_scope_assignment(self) -> None:
        rule = SkillRule(
            rule_id="r1",
            condition="file list visible",
            instruction="tap file",
            n_pos={ScopeLevel.APPLICATION: 4, ScopeLevel.CROSS_APPLICATION: 1},
            n_neg={ScopeLevel.APPLICATION: 0, ScopeLevel.CROSS_APPLICATION: 0},
            diversity={ScopeLevel.APPLICATION: 3, ScopeLevel.CROSS_APPLICATION: 1},
        )
        self.assertEqual(propose_scope(rule), ScopeLevel.APPLICATION)

    def test_mtfd_transient_vs_defect(self) -> None:
        res_transient = diagnose_trajectories(
            instruction="Confirm settings",
            observable_history=[
                {"failure_step": 3, "rule_id": "r2", "followed_rule": True},
                {"failure_step": 3, "rule_id": "r2", "followed_rule": True, "transient_overlay": True},
            ],
            version_diffs=[{"added": [], "deleted": [], "modified": []}],
        )
        self.assertEqual(res_transient.category, DiagnosisCategory.TRANSIENT_DISRUPTION)

        res_defect = diagnose_trajectories(
            instruction="Open Report.pdf",
            observable_history=[
                {"failure_step": 2, "rule_id": "r1", "followed_rule": True},
                {"failure_step": 2, "rule_id": "r1", "followed_rule": True},
            ],
            version_diffs=[{"added": [], "deleted": [], "modified": []}],
        )
        self.assertEqual(res_defect.category, DiagnosisCategory.PROCEDURAL_DEFECT)

    def test_rav_narrowing_prevents_regression(self) -> None:
        base_rule = SkillRule(
            rule_id="files_action",
            condition="Files list visible",
            instruction="Long press file",
            scope=ScopeLevel.APPLICATION,
            provenance=["Files"],
        )
        lib = SkillLibrary({"files_action": base_rule})

        history = [
            HistoricalTask(
                task_id="T_select",
                application="Files",
                state_signature="Files list visible",
                intent="select_file",
                invoked_rules=["files_action"],
                cached_baseline_score=1.0,
            )
        ]

        # Candidate overwrites rule at APPLICATION scope without excluding select_file -> causes regression
        candidate = SkillRule(
            rule_id="files_action",
            condition="Files list visible",
            instruction="Tap file",
            scope=ScopeLevel.APPLICATION,
            provenance=["Files"],
        )

        def mock_replay(cand_lib: SkillLibrary, task: HistoricalTask) -> float:
            r = cand_lib.rules["files_action"]
            if "exclude intent: select_file" in r.condition:
                return 1.0
            return 0.0

        cfg = {"rav": {"validation_budget_k": 4, "min_source_gain_gamma": 0.5, "regression_tolerance_epsilon": 0.05}}
        decision, updated_lib = run_gdv_step(lib, history, candidate, source_gain=1.0, replay_fn=mock_replay, cfg=cfg)
        self.assertEqual(decision, ValidationDecision.ACCEPT)
        self.assertEqual(updated_lib.rules["files_action"].scope, ScopeLevel.TASK)
        self.assertIn("exclude intent: select_file", updated_lib.rules["files_action"].condition)

    def test_metrics(self) -> None:
        self.assertAlmostEqual(compute_sr([True, False, True, True]), 75.0)
        self.assertAlmostEqual(compute_tsr([True, False]), 50.0)
        self.assertAlmostEqual(compute_rr([True, True, True, True], [True, False, True, True]), 25.0)
        self.assertAlmostEqual(compute_faa(["a", "b", "c"], ["a", "b", "d"]), 200.0 / 3.0)


if __name__ == "__main__":
    unittest.main()
