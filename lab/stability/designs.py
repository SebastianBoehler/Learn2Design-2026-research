"""Design sets for the stability study and the per-design analysis.

    PYTHONPATH=~/Documents/GitHub/differometor-fast/src .venv/bin/python -m lab.stability.designs \
        --set deep --out .journal/day-review-20261011/fused2/data/stability-20261021 [--worker 1 --reverse]

Sets: deep = 10 deepest R3 broadband + 10 deepest fac1; band = t1A (30) + best t2A per band;
controls = t1B (30) + t1C (30); robust = rob0.9 (10); gravitune = GraviTune's 5 best full-grid designs.
One JSON row per design, appended to <set>.<worker>.jsonl; workers share a set through claims/.
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

DATA = Path(".journal/day-review-20261011/fused2/data")
RES = DATA / "results" / "galvani-20261021.jsonl"
GT_MAPPED = Path.home() / (
    "Library/Application Support/Claude/side-session-notes/"
    "local_fdf8bbc9-7155-4a09-9af0-1dba18b5f165/gravitune-rescore/mapped.json"
)
FP, Q = 1.0, 1e4  # physical pendulum default (Hz, quality factor)
LOCAL_FC = [1, 10, 100, 1e3, 1e4, 1e5]  # local control bandwidths (Hz)


def _jsonl(path):
    return [json.loads(l) for l in open(path) if l.strip()]


def design_set(name):
    out = []
    if name == "deep":
        for fn, arm in (("designs_r3.jsonl", "R3"), ("fac1.jsonl", "fac1")):
            rows = sorted((r for r in _jsonl(DATA / fn) if r.get("best_bounded")), key=lambda r: r["best"])[:10]
            out += [
                dict(
                    id=f"{arm}-{k}-{r['topology_seed']}",
                    arm=arm,
                    band=None,
                    topology_seed=int(r["topology_seed"]),
                    loss=r["best"],
                    x=r["best_bounded"],
                )
                for k, r in enumerate(rows)
            ]
        return out
    if name == "gravitune":  # GraviTune's best full-grid 3x3 broadband designs (tools/gravitune_rescore)
        kept = sorted(json.load(open(GT_MAPPED))["kept"], key=lambda r: r["loss"])[:5]
        return [
            dict(
                id=f"GT-rank{r['rank']}",
                arm="GraviTune",
                band=None,
                topology_seed=None,
                topology=r["topology"],
                loss=r["loss"],
                x=r["bounded"],
            )
            for r in kept
        ]
    rows = [r for r in _jsonl(RES) if r.get("status") == "success"]
    arm_of = lambda r: r["task"].split("-")[0]
    if name == "band":
        sel = [r for r in rows if arm_of(r) == "t1A" and r.get("band")]
        best = {}
        for r in rows:
            if arm_of(r) == "t2A" and r.get("band") and (r["band"] not in best or r["best"] < best[r["band"]]["best"]):
                best[r["band"]] = r
        sel += list(best.values())
    elif name == "controls":
        sel = [r for r in rows if arm_of(r) in ("t1B", "t1C") and r.get("band")]
    elif name == "robust":
        sel = [r for r in rows if arm_of(r) == "rob0.9"]
    else:
        raise ValueError(name)
    return [
        dict(
            id=r["task"],
            arm=arm_of(r),
            band=r.get("band"),
            topology_seed=int(r["topology_seed"]),
            loss=r["best"],
            x=r["best_bounded"],
        )
        for r in sel
    ]


def analyse(d, full=True):
    """full=False skips the single-mass attribution and the damping-only sweep (control arms)."""
    from lab.mechanism.core import build_problem, pair_index
    from lab.stability.kmatrix import Coupling
    from lab.stability.nyquist import KCache, count, chi, max_growth, auto_fmax, _Sub

    t0 = time.time()
    if d.get("topology"):
        from dfbench.problems import UIFOProblem

        p = UIFOProblem(size=3, topology=d["topology"], n_frequencies=50)
    else:
        p = build_problem(d["topology_seed"], d["band"])
    x, idx, S = np.asarray(d["x"], float), pair_index(p), p._setup[0]
    masses = {
        n: float(x[idx[(n, "mass")]]) if (n, "mass") in idx else float(dd["properties"]["mass"])
        for n, dd in S.nodes(data=True)
        if dd["component"] == "free_mass"
    }
    cp = Coupling(p._q_arrays, x, S, masses)
    k0 = KCache(cp)
    fmax = auto_fmax(k0, cp.m, FP)
    # coupled masses: loop gain |chi_i| * ||K_i,:|| above 1e-3 anywhere on the sampled grid (wide of the
    # pendulum resonance). Uncoupled masses are plain damped pendulums and are left out of the count.
    fg = k0.f[(k0.f < 0.3 * FP) | (k0.f > 3 * FP)]
    g = np.max(np.abs(chi(fg, cp.m, FP, Q))[:, :, None] * np.abs(k0.get(fg)), axis=(0, 2))
    coupled = np.where(g > 1e-3)[0]
    K0 = np.real(k0.get(np.array([1e-3]))[0])
    del k0
    sub = KCache(cp, keep=coupled)  # cache only the coupled block (memory)
    m_sub = cp.m[coupled]
    base = count(sub, m_sub, FP, Q, fmax=fmax)
    cnt = lambda *a, **k: count(*a, max_doublings=1, **k)  # secondary counts: one consistency doubling
    row = dict(
        id=d["id"],
        arm=d["arm"],
        band=d["band"],
        topology_seed=d["topology_seed"],
        loss=d["loss"],
        topology=d.get("topology"),
        n_masses=len(cp.m),
        n_coupled=int(len(coupled)),
        carrier_residual=cp.carrier_residual,
        solve_residual=cp.max_residual,
        Z=base["Z"],
        Z_raw=base["Z_raw"],
        static=base["static"],
        unresolved=base["unresolved"],
        converged=base["converged"],
        fmax=fmax,
        points=base["points"],
    )
    rc = base
    # sensitivity to the suspension model: softer (0.1 Hz) pendulums, lower Q
    row["Z_fp0.1"] = cnt(sub, m_sub, 0.1, Q, fmax=fmax)["Z"]
    row["Z_Q100"] = cnt(sub, m_sub, FP, 100.0, fmax=fmax)["Z"]
    if base["Z"]:
        row["growth"] = max_growth(sub, m_sub, rc["Z"], FP, Q, fmax=fmax)
        gains = g[coupled]
        top = np.argsort(-gains)[: 10 if full else 0]
        light = np.where(m_sub < 1.0)[0]
        heavy = np.where(m_sub >= 1.0)[0]
        groups = {"light_rigid": heavy, "heavy_rigid": light}
        row["groups"] = {
            k: cnt(_Sub(sub, v), m_sub[v], FP, Q, fmax=fmax)["Z"] if len(v) else 0 for k, v in groups.items()
        }
        inv = []
        for j in top:
            keep = np.r_[0:j, j + 1 : len(coupled)]
            r = cnt(_Sub(sub, keep), m_sub[keep], FP, Q, fmax=fmax)
            J = coupled[j]
            inv.append(
                dict(
                    name=cp.names[J],
                    mass=float(m_sub[j]),
                    Z_without=r["Z"],
                    K0=float(K0[J, J]),
                    f_spring=float(np.sqrt(abs(K0[J, J]) / m_sub[j]) / (2 * np.pi)),
                    gain=float(gains[j]),
                )
            )
        row["involved"] = inv
        # local PD control on every coupled mass: chi = 1/(m (s^2 + 2 wc s + wc^2)), smallest stabilising wc
        row["local_control"] = []
        for fc in LOCAL_FC:
            r = cnt(sub, m_sub, fc, 0.5, fmax=fmax)
            row["local_control"].append(dict(fc=fc, Z=r["Z"], unresolved=r["unresolved"]))
        ok = [c["fc"] for c in row["local_control"] if c["Z"] == 0]
        row["fc_min"] = min(ok) if ok else None
        # velocity damping only (no added stiffness): cannot remove a static instability
        row["damping_only"] = []
        for fd in LOCAL_FC if full else []:
            r = cnt(sub, m_sub, FP, Q, G=2 * np.pi * fd, fmax=fmax)
            row["damping_only"].append(dict(f_damp=fd, Z=r["Z"]))
    row["max_abs_K0"] = float(np.max(np.abs(K0)))
    row["seconds"] = time.time() - t0
    return row


def _done(out, name):
    return {json.loads(l)["id"] for fn in out.glob(f"{name}.*.jsonl") for l in open(fn) if l.strip()}


def _claim(out, d):
    """Atomic per-design claim so several workers can share a set. The owner refreshes it every minute
    (_heartbeat); a claim untouched for 15 min belongs to a dead worker and is taken over."""
    c = out / "claims" / f"{d['id']}.claim"
    c.parent.mkdir(exist_ok=True)
    if c.exists() and time.time() - c.stat().st_mtime > 900:
        c.unlink(missing_ok=True)
    try:
        c.open("x").close()
        return True
    except FileExistsError:
        return False


def _heartbeat(path):
    import threading

    stop = threading.Event()

    def beat():
        while not stop.wait(60):
            path.touch(exist_ok=True)

    threading.Thread(target=beat, daemon=True).start()
    return stop


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--worker", default="0", help="tag of this worker's output file <set>.<worker>.jsonl")
    ap.add_argument("--reverse", action="store_true", help="take designs from the end of the list")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{a.set}.{a.worker}.jsonl"
    todo = design_set(a.set)[::-1] if a.reverse else design_set(a.set)
    for d in todo:
        if d["id"] in _done(out, a.set) or not _claim(out, d):
            continue
        stop = _heartbeat(out / "claims" / f"{d['id']}.claim")
        try:
            row = analyse(d, full=a.set in ("deep", "band"))
        except Exception as e:  # record and continue; a failed design is reported, not hidden
            row = dict(id=d["id"], arm=d["arm"], band=d["band"], error=repr(e))
        finally:
            stop.set()
        with open(path, "a") as fh:
            fh.write(json.dumps(row) + "\n")
        import gc
        import jax

        jax.clear_caches()  # one jitted builder per design otherwise accumulates (GBs over a shard)
        gc.collect()
        print(json.dumps({k: v for k, v in row.items() if k not in ("local_control", "damping_only")}), flush=True)


if __name__ == "__main__":
    main()
