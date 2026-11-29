"""HX5 frame: the worker rewrites global40's racing module (steered-r14's `search(ctx)`); everything else is global40.

global40 = CT1 policy `global` (lab/ct1, unchanged): the racing module runs `search(ctx)` on HX1's Context until 40 %
of the budget, the 16 best distinct full-fidelity points become S2fTX's chains, commit checks at 0.40 (threshold -0.3)
and 0.58 (fallback), then the fused refinement. HX5 runs it with lib-v5 (lab/hx5/runner.py). BASE is steered-r14
verbatim (sha256 1abced0f...). Protocol: docs/research/2026-11-29-hx5-protocol.md.
"""
import ast
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
F2 = ROOT / ".journal/day-review-20261011/fused2"
STEERED = F2 / "data/hx1-20261126/cands/fresh-leo-b7/steered-r14.py"
STEERED_SHA = "1abced0fd777b7ff86a46c32667a229b13541b90cddee94b8f809e1ec408b97f"
DIAG_TABLE = F2 / "data/hx4-20261128/donor-diag-table.json"
DIAG_COLS = ("feasible", "n_hard_at_limit", "max_hard_MW", "n_gt_1MW", "n_soft_at_limit", "legs_gt3MW", "legs_gt1MW",
             "series3", "lock_frac")
GLOBAL_FRAC, THRESHOLD, FRESH = 0.40, -0.3, 256
RESERVED = {"HX5Frame"}

sys.path.insert(0, str(ROOT / "lab/hx1"))
from sandbox import check as sandbox_check  # noqa: E402


def base_code():
    code = STEERED.read_text()
    assert hashlib.sha256(code.encode()).hexdigest() == STEERED_SHA, "steered-r14 changed"
    return code


def sha(code):
    return hashlib.sha256(code.encode() if isinstance(code, str) else code).hexdigest()


def check(code):
    """None if the worker's module may run, else a one-line reason (HX1 sandbox rules plus a top-level search;
    an optional prepare(train) is allowed, owner update of November 29)."""
    if not code or not code.strip():
        return "no python block found"
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return f"syntax error: {e}"
    names = {n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    if names & RESERVED:
        return f"defines reserved names: {sorted(names & RESERVED)}"
    return sandbox_check(code)
