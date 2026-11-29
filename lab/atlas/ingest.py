"""Read what our runs already recorded (no simulation): one row per unique successful run, its best-so-far curve,
its chain (row) end merits and ST1's power diagnostics.

Sources are every `**/result.json` under the campaign data root (fused_runner schema learn2design.ferranti-result.v1)
plus ST1's `diag-*.jsonl`. A run is identified by sha256 of (topology seed, endpoint, curve): byte copies of one run in
two campaign folders count once. Objective variants are kept but labelled (`objective`): `standard` is the competition
objective; GraviTune band objectives and the robust power-margin track are other landscapes.
"""
import hashlib
import json
import re
from pathlib import Path

ROWS_RE = re.compile(r"rows \[([^\]]*)\]")


def case_names(root):
    """topology seed -> readable case name (r4-c1, r3-c2, f4-c3, fx-c1 ...) from the case sets we know."""
    names = {}
    root = Path(root)
    for rel, prefix in (("official-round4/r4cases.txt", "r4"), ("r3cases.txt", "r3")):
        p = root / rel
        if p.exists():
            for line in p.read_text().splitlines():
                f = line.split()
                if len(f) >= 2:
                    names.setdefault(int(f[1]), f"{prefix}-c{f[0]}")
    for p in sorted(root.glob("hx4-*/*-cases.json")):
        for c in json.loads(p.read_text()).get("cases", []):
            names.setdefault(int(c["topology_seed"]), c["case"])
    return names


def objective_of(r):
    if r.get("band"):
        return f"band:{r['band']}"
    if r.get("power_margin"):
        return f"power_margin:{r['power_margin'].get('factor')}"
    return "standard"


def chain_ends(r):
    """End merits of the parallel rows (chains) from the run's last 'rows [...]' log line; [] if none."""
    for line in reversed(r.get("phase_log") or []):
        m = ROWS_RE.search(line)
        if m and m.group(1).strip():
            try:
                return [float(v) for v in m.group(1).split(",")]
            except ValueError:
                return []
    return []


def run_id(r):
    key = json.dumps([r.get("topology_seed"), r.get("best_bounded"), r.get("curve")])
    return hashlib.sha256(key.encode()).hexdigest()[:16]


def design_key(seed, x):
    """Same key as lab/agentkit/design.diag_key: topology seed + sha of the endpoint's JSON."""
    return f"{int(seed)}-{hashlib.sha256(json.dumps(x).encode()).hexdigest()[:16]}"


def scan(root):
    """-> dict(runs, curves, chains, sources). Only successful runs with an endpoint and a curve."""
    root = Path(root)
    names = case_names(root)
    runs, curves, chains, seen, skipped = [], [], [], set(), 0
    for p in sorted(root.glob("**/result.json")):
        try:
            r = json.loads(p.read_text())
        except (OSError, ValueError):
            skipped += 1
            continue
        if r.get("status") != "success" or not r.get("best_bounded") or not r.get("curve") or r.get("best") is None:
            skipped += 1
            continue
        rid = run_id(r)
        if rid in seen:
            continue
        seen.add(rid)
        seed = int(r["topology_seed"])
        rel = p.relative_to(root)
        ct1 = r.get("ct1") or {}
        gp = ct1.get("global_phase") or {}
        runs.append(dict(
            run=rid, path=str(rel.parent), campaign=rel.parts[0], task=r.get("task"), topology_seed=seed,
            case=names.get(seed, f"t{seed}"), optimizer_seed=r.get("optimizer_seed"), budget=float(r.get("budget") or 0),
            cluster=r.get("cluster"), optimizer=r.get("optimizer"), objective=objective_of(r), best=float(r["best"]),
            eval_count=r.get("eval_count"), evaluations_total=r.get("evaluations_total") or r.get("eval_count"),
            evals_per_second=r.get("evals_per_second"), seconds=r.get("objective_seconds_at_return"),
            handoff_t=gp.get("handoff_t"), design=design_key(seed, r["best_bounded"]),
            x=json.dumps(r["best_bounded"])))
        curves += [dict(run=rid, t=float(t), loss=float(v)) for t, v in (c[:2] for c in r["curve"])]
        for i, v in enumerate(chain_ends(r)):
            chains.append(dict(run=rid, kind="row_end", idx=i, loss=v))
        for i, v in enumerate(gp.get("handoff_merits") or []):
            chains.append(dict(run=rid, kind="handoff", idx=i, loss=float(v)))
    return dict(runs=runs, curves=curves, chains=chains, skipped=skipped)


def st1_diagnostics(root):
    """ST1's existing power diagnostics keyed by design key (finals and starts; CPU float64, official limits)."""
    root = Path(root)
    out = {}
    for p in sorted(root.glob("st1-*/diag-*.jsonl")):
        src = {}
        fin = p.with_name(p.name.replace("diag-", ""))
        if fin.exists():  # diag rows carry no x; finals/starts rows in the same order do
            src = [json.loads(l) for l in fin.read_text().splitlines() if l.strip()]
        diags = [json.loads(l) for l in p.read_text().splitlines() if l.strip()]
        for d, s in zip(diags, src if len(src) == len(diags) else [None] * len(diags)):
            if s and s.get("best_bounded"):
                out[design_key(d["topology_seed"], s["best_bounded"])] = d
    return out
