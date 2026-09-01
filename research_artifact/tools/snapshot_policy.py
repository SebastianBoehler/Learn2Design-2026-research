from pathlib import Path

SNAPSHOT_CUTOFF = "EXP-076"
LIVE_EXPERIMENT = "none"
LIVE_PATH_MARKER = "__no_live_experiment__"

SOURCE_SUFFIXES = {
    ".md",
    ".py",
    ".sha256",
    ".sh",
    ".toml",
    ".txt",
    ".yaml",
    ".yml",
}
SOURCE_ROOTS = (
    ".weco/overnight_a100",
    ".weco/a100_first_experiments",
    ".weco/handoffs",
    ".weco/research",
    ".weco/uifo_adam_proxy",
    "docs",
    "learn2design",
    "lab",
)
SOURCE_FILES = ("README.md", "LICENSE", "pyproject.toml")
SKIP_SOURCE_PARTS = {
    ".runs",
    ".venv",
    "__pycache__",
    "artifacts",
    "htmlcov",
    "logs",
    "results",
}

RAW_ROOTS = (
    ".weco/overnight_a100",
    ".weco/a100_first_experiments",
    "run_data",
)
TRACE_ROOTS = (".weco/uifo_adam_proxy/.runs",)
TRACE_SUFFIXES = {".json", ".jsonl", ".py", ".txt"}
RAW_FILES = (
    ".weco/uifo_adam_proxy/last_result.json",
    ".weco/overnight_a100/exp060_confident_role_prior/final/local_model.json",
    ".weco/overnight_a100/exp060_confident_role_prior/final/local_probe_report.json",
    ".weco/overnight_a100/exp061_selector_label_audit/final/local_probe_report.json",
    "run_data/exp063_action_label_audit/preregistration.json",
    "run_data/exp064_h100_probe/attempts/jqqucgqowxxbbj/probe.json",
    "run_data/exp065_role_prior_action_labels/campaign.json",
    "run_data/exp065_role_prior_action_labels/campaign-progress.json",
    "run_data/exp065_role_prior_action_labels/wave_a_summary.json",
    "run_data/exp067_policy_hypothesis/preregistration.json",
    "run_data/exp068_active_trajectory_preflight/preregistration.json",
    "run_data/exp069_action_viability/campaign.json",
    "run_data/exp069r_action_viability/campaign.json",
    "run_data/exp069s_action_viability/campaign.json",
    "run_data/exp072_parallel_adam/campaign.json",
    "run_data/exp072_parallel_adam/stage_a_summary.json",
    "run_data/exp073_parallel_scale/campaign.json",
    "run_data/exp074_detached_recovery/campaign.json",
    "run_data/exp074_detached_recovery/campaign_retry.json",
    "run_data/exp074_detached_recovery/infrastructure/retry_probe.json",
    "run_data/exp074_detached_recovery/infrastructure/retry_setup.json",
    "run_data/exp074_detached_recovery/recovery_summary.json",
    "run_data/exp075_replicated_parallel8/campaign.json",
    "run_data/exp075_replicated_parallel8/control_divergence_audit.json",
    "run_data/exp075_replicated_parallel8/gate_summary.json",
    "run_data/exp075_replicated_parallel8/infrastructure/runtime_probe.json",
    "run_data/exp075_replicated_parallel8/infrastructure/setup.json",
    "run_data/exp076_public_naadam/authority_audit.json",
    "run_data/exp076_public_naadam/campaign.json",
    "run_data/exp076_public_naadam/infrastructure/setup.json",
    "run_data/exp076r_public_naadam/authority_audit.json",
    "run_data/exp076r_public_naadam/campaign.json",
    "run_data/exp076r_public_naadam/stage_a_gate.json",
    "run_data/exp076r_public_naadam/infrastructure/setup.json",
    "run_data/exp076r_public_naadam/infrastructure/runtime_probe.json",
)

DERIVED_VIEWS = {
    ".weco/overnight_a100/analysis/campaign_atlas/artifacts/run_catalog.csv":
        "evidence/tables/run_catalog.csv",
    ".weco/overnight_a100/analysis/campaign_atlas/artifacts/experiment_summary.csv":
        "evidence/tables/experiment_summary.csv",
    ".weco/overnight_a100/analysis/campaign_atlas/artifacts/paired_gates.csv":
        "evidence/tables/paired_gates.csv",
    ".weco/overnight_a100/analysis/campaign_atlas/artifacts/official_baselines.csv":
        "evidence/tables/official_baselines.csv",
    ".weco/overnight_a100/analysis/campaign_atlas/artifacts/campaign_atlas_report.md":
        "evidence/reports/campaign_atlas_report.md",
    ".weco/overnight_a100/analysis/2026-08-17-full-campaign-retrospective.md":
        "evidence/reports/full_campaign_retrospective.md",
    ".weco/overnight_a100/analysis/2026-08-18-exp049-exp053-thread-retrospective.md":
        "evidence/reports/exp049_exp053_thread_retrospective.md",
    ".weco/overnight_a100/analysis/2026-08-17-final-implementation-review.md":
        "evidence/reports/final_implementation_review.md",
}


def _is_live(path: Path) -> bool:
    return LIVE_PATH_MARKER in path.as_posix().lower()


def source_paths(repo_root: Path) -> list[Path]:
    paths: set[Path] = set()
    for relative in SOURCE_FILES:
        path = repo_root / relative
        if path.is_file():
            paths.add(path)
    for relative in SOURCE_ROOTS:
        root = repo_root / relative
        if not root.exists():
            continue
        for path in root.rglob("*"):
            if not path.is_file() or path.suffix.lower() not in SOURCE_SUFFIXES:
                continue
            rel = path.relative_to(repo_root)
            if _is_live(rel) or any(part in SKIP_SOURCE_PARTS for part in rel.parts):
                continue
            paths.add(path)
    return sorted(paths, key=lambda item: item.relative_to(repo_root).as_posix())


def raw_paths(repo_root: Path) -> list[Path]:
    paths: set[Path] = set()
    for relative in RAW_FILES:
        path = repo_root / relative
        if path.is_file():
            paths.add(path)
    for relative in RAW_ROOTS:
        root = repo_root / relative
        if not root.exists():
            continue
        for path in root.rglob("*"):
            rel = path.relative_to(repo_root)
            if (
                not path.is_file()
                or path.suffix.lower() not in {".json", ".npy"}
                or _is_live(rel)
                or "results" not in rel.parts
            ):
                continue
            paths.add(path)
    for relative in TRACE_ROOTS:
        root = repo_root / relative
        if not root.exists():
            continue
        for path in root.rglob("*"):
            if path.is_file() and path.suffix.lower() in TRACE_SUFFIXES:
                paths.add(path)
    return sorted(paths, key=lambda item: item.relative_to(repo_root).as_posix())
