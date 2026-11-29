"""Run values and curves from pulled raw directories (fused_runner result.json; HX5's run_value for the end value)."""
import importlib.util
import json
from pathlib import Path

from . import paths as P

_spec = importlib.util.spec_from_file_location("hx5_score", P.ROOT / "lab/hx5/hx5_score.py")
HS = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(HS)
at = HS.at


def curve(dst, name):
    p = Path(dst) / name / "result.json"
    if not p.exists():
        return None
    r = json.loads(p.read_text())
    return [tuple(x[:2]) for x in r.get("curve") or []] if r.get("status") == "success" else None


def value(dst, name, budget):
    """(best feasible loss at the budget or None, info) — HX5's pre-registered run value."""
    return HS.run_value(Path(dst), name, budget)


def batch_values(batch_rows):
    """{key: value or None} for one lab batch (pulled)."""
    out = {}
    for r in batch_rows:
        out[r["key"]], _ = value(P.RAW / r["batch"], r["key"], r["budget"])
    return out


def null_values(name):
    """Null-calibration values (project config `noise`): '<name>.json' when the campaign wrote it, else read from its
    raw dir (whatever has finished)."""
    p = P.NOISE["null_dir"] / f"{name}.json"
    if p.exists():
        return {k: v for k, v in json.loads(p.read_text())["values"].items()}
    d = P.NOISE["null_dir"] / "raw" / name
    if not d.exists():
        return {}
    keys = sorted({x.name for x in d.iterdir() if x.is_dir()})
    return {k: value(d, k, P.NOISE["budget"])[0] for k in keys}


def curve_at(dst, name, s):
    """Best feasible full-fidelity loss logged by objective second s of a successful run (None: nothing by then)."""
    c = curve(dst, name)
    return None if c is None else at(c, s)


def batch_values_at(batch_rows, s):
    return {r["key"]: curve_at(P.RAW / r["batch"], r["key"], s) for r in batch_rows}


def null_values_at(name, s):
    """Null-calibration values at objective second s, read from the campaign's raw curves."""
    d = P.NOISE["null_dir"] / "raw" / name
    if not d.exists():
        return {}
    return {x.name: curve_at(d, x.name, s) for x in sorted(d.iterdir()) if x.is_dir()}
