"""Structured prompt templates for GDV (Appendix G)."""

EXECUTION_SYSTEM_PROMPT = (
    "You are a GUI agent operating in an interactive visual environment. "
    "Complete the user instruction accurately within the step budget. "
    "Always prioritize explicit user constraints over retrieved procedural rules."
)

DIAGNOSIS_SYSTEM_PROMPT = (
    "You are a revision-aware GUI failure diagnostician. Distinguish persistent "
    "procedural skill defects from non-adherence and transient interface disruptions "
    "using only observable screenshots, accessibility states, actions, and skill version diffs."
)

REVISION_SYSTEM_PROMPT = (
    "You are a precise GUI skill editor. Edit only the specific rule implicated by a "
    "confirmed procedural defect and preserve all unrelated rules. Make visual interface "
    "states and user intent constraints explicit in the condition."
)

NARROWING_SYSTEM_PROMPT = (
    "You are refining a candidate GUI skill edit that improved the source task but "
    "caused a regression on one or more historical tasks. Restrict the condition and "
    "narrow the scope so the rule applies to the source task without triggering on regressed tasks."
)


def build_diagnosis_prompt(task_instruction: str, observable_history: str, version_diffs: str) -> str:
    return (
        f"Task Instruction: {task_instruction}\n"
        f"Observable History H_obs:\n{observable_history}\n"
        f"Skill Version Diffs Delta_S:\n{version_diffs}\n"
        "Output JSON with keys: failure_step, implicated_rule_id, evidence, category "
        "(one of procedural_defect, non_adherence, transient_disruption, unresolved)."
    )


def build_narrowing_prompt(source_summary: str, regressed_summary: str, candidate_rule: str) -> str:
    return (
        f"Source Task I_s: {source_summary}\n"
        f"Regressed Historical Task I_reg: {regressed_summary}\n"
        f"Candidate Rule:\n{candidate_rule}\n"
        "Restrict condition c and narrow scope to prevent regression on I_reg."
    )
