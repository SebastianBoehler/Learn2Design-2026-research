"""PB1 donor census (CPU): power-routing structure of donor pools from outside our broadband 3x3 library.

Every design is evaluated on its own topology with the official broadband objective at the official limits
(lab/st1/diagnose.py) and gets ST1's routing numbers plus circ_share (lab.pb1.readout.cell_share).

Pools
  band  our per-band endpoints (GraviTune band objectives): data/depth/*.jsonl (the originals behind the
        lib-band-* entries not in lib-v5; those entries are their C4 rotations) and atlas runs 'band:*'.
  gt    GraviTune 'full' (template-representable) 3x3 runs: top --gt-per-band per band file by the band
        re-score (tools/gravitune_cache/out/*.jsonl) and top --gt-broadband of broadband.jsonl; parameters
        read from the dataset h5 files (multi-band runs: the row of that band), bounded as tools/gravitune_bands.py.
  ref   --n-ref random lib-v5 entries (seed 0) = our class.
Size-4 dataset designs are not included (see the PB1 note in the report).

    .venv/bin/python -m lab.pb1.donor_census run [--workers 12]   # writes data/pb1-20261130/donor-census.jsonl
    .venv/bin/python -m lab.pb1.donor_census summary              # per-pool table + structurally different list
"""
import argparse
import contextlib
import json
import os
import random
import sqlite3
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
F2 = ROOT / ".journal/day-review-20261011/fused2"
D = F2 / "data"
OUT = D / "pb1-20261130/donor-census.jsonl"
GT = ROOT / "tools/gravitune_cache"
PY = str(ROOT / ".venv/bin/python")
FIELDS = ("loss", "feasible", "penalty", "sensitivity_loss", "max_hard_MW", "n_hard_at_limit", "n_gt_1MW",
          "legs_gt1MW", "legs_gt3MW", "series3", "lock_frac", "top_legs", "top_leg_MW", "hard_MW")


def band_pool():
    rows, seen = [], set()
    for f in sorted((D / "depth").glob("*.jsonl")):
        for i, line in enumerate(f.read_text().splitlines()):
            r = json.loads(line)
            rows.append(dict(pool="band", source=f"depth/{f.name}#{i}", band=r.get("band", f.stem),
                             topology_seed=int(r["topology_seed"]), x=json.loads(r["best_bounded"])
                             if isinstance(r["best_bounded"], str) else r["best_bounded"], ref_loss=float(r["best"])))
    con = sqlite3.connect(D / "lab/atlas/atlas.sqlite")
    for run, obj, seed, best, x in con.execute("select run, objective, topology_seed, best, x from runs "
                                                "where objective like 'band:%' and x is not null order by run"):
        rows.append(dict(pool="band", source=f"atlas:{run}", band=obj.split(":", 1)[1], topology_seed=int(seed),
                         x=json.loads(x), ref_loss=best))
    out = []
    for r in rows:  # drop exact duplicates (depth rows re-imported into the atlas)
        k = (r["topology_seed"], tuple(np.round(r["x"], 9)))
        if k not in seen:
            seen.add(k)
            out.append(r)
    return out


def gt_pool(per_band, n_broadband):
    import h5py
    sys.path.append(str(GT / "examples"))
    import h5_json as h5j
    picks = []
    for f in sorted((GT / "out").glob("*.jsonl")):
        band = f.stem
        rs = [json.loads(l) for l in f.read_text().splitlines() if l.strip()]
        rs = [r for r in rs if r["kind"] == "full" and r.get("evaluator") in (None, "template") and r.get("topology")
              and r.get("coupling") is None and r.get("rescored") is not None and not r.get("error")]
        rs.sort(key=lambda r: r["rescored"])
        picks += [(band, r) for r in rs[:n_broadband if band == "broadband" else per_band]]
    out = []
    for band, r in picks:
        with h5py.File(GT / "files" / r["file"], "r") as h:
            raw = np.asarray(h5j.read_h5_json(h["runs"][r["run"]]["best_parameters"]), dtype=float)
        if raw.ndim == 2:
            raw = raw[r["ranges"].index(band)] if band in r["ranges"] else raw[0]
        out.append(dict(pool="gt", source=f"{r['file']}#{r['run']}", band=band, topology=r["topology"],
                        raw=raw.ravel().tolist(), ref_loss=r["rescored"], ranges=r["ranges"]))
    return out


def ref_pool(n):
    ents = json.loads((F2 / "assets/lib-v5.json").read_text())["entries"]
    idx = random.Random(0).sample(range(len(ents)), n)
    return [dict(pool="ref", source=f"lib-v5#{i}:{ents[i]['source']}", band="broadband", topology=ents[i]["topology"],
                 topology_seed=int(ents[i]["topology_seed"]), kv=ents[i]["kv"], ref_loss=float(ents[i]["loss"]))
            for i in idx]


def _worker(path):
    import jax
    jax.config.update("jax_enable_x64", True)
    sys.path[:0] = [str(F2), str(ROOT / "lab/st1"), str(ROOT)]
    from dfbench.problems import UIFOProblem
    import diagnose
    from pf0_power_census import tracer as make_tracer
    from s2ft_base import pair_key
    from lab.atlas.physics import _jit_simulate, _restore_simulate
    from lab.pb1.readout import cell_share
    rows = [json.loads(l) for l in Path(path).read_text().splitlines() if l.strip()]
    cur = None
    for r in rows:
        tk = r.get("topology") or r["topology_seed"]
        try:
            if cur is None or cur[0] != tk:
                _restore_simulate()
                with contextlib.redirect_stdout(sys.stderr):
                    p = (UIFOProblem(size=3, topology=r["topology"]) if r.get("topology")
                         else UIFOProblem(size=3, topology_seed=int(r["topology_seed"])))
                info = p.structure_info
                info = info() if callable(info) else info
                _jit_simulate(p)
                cur = (tk, p, make_tracer(p), [pair_key(q) for q in p.optimization_pairs], info["topology_string"])
            _, p, tr, keys, topo = cur
            if "raw" in r:  # GraviTune: sigmoid onto the template bounds, angles on [0, 360]
                names = [p._property_name_from_optimization_pair(q) for q in p._optimization_pairs]
                lo = np.array([0.0 if n == "angle" else p.bounds[0][k] for k, n in enumerate(names)])
                hi = np.array([360.0 if n == "angle" else p.bounds[1][k] for k, n in enumerate(names)])
                if len(r["raw"]) != len(lo):
                    raise ValueError(f"n_params {len(r['raw'])} != {len(lo)}")
                x = lo + (hi - lo) / (1 + np.exp(-np.asarray(r.pop("raw"))))
            elif "kv" in r:
                kv = r.pop("kv")
                miss = [k for k in keys if k not in kv]
                if miss:
                    raise KeyError(f"{len(miss)} keys missing, e.g. {miss[0]}")
                x = np.array([float(kv[k]) for k in keys])
            else:
                x = np.asarray(r["x"], float)
            d = diagnose.diagnose(p, tr, keys, x)
            out = dict(r, topology=topo, x=[float(v) for v in x], **{k: d[k] for k in FIELDS})
            out["circ_share"] = cell_share(d, topo)
        except Exception as e:  # noqa: BLE001  recorded; the design gets no physics
            out = {k: v for k, v in r.items() if k not in ("raw", "kv")}
            out["error"] = f"{type(e).__name__}: {e}"[:300]
        print(json.dumps(out), flush=True)


def run(a):
    todo = band_pool() + gt_pool(a.gt_per_band, a.gt_broadband) + ref_pool(a.n_ref)
    done = {(r["pool"], r["source"], r["band"]) for r in map(json.loads, OUT.read_text().splitlines())
            if "error" not in r} if a.resume and OUT.exists() else set()
    todo = [r for r in todo if (r["pool"], r["source"], r["band"]) not in done]
    by = {}
    for r in todo:
        by.setdefault(r.get("topology") or r["topology_seed"], []).append(r)
    groups = [[] for _ in range(a.workers)]
    for rs in sorted(by.values(), key=len, reverse=True):
        min(groups, key=lambda g: len({x.get("topology") or x["topology_seed"] for x in g}) * 20 + len(g) * 3).extend(rs)
    env = dict(os.environ, JAX_PLATFORMS="cpu", OMP_NUM_THREADS="1", PYTHONPATH=str(ROOT),
               XLA_FLAGS="--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1")
    print(f"{len(todo)} designs on {len(by)} topologies, {a.workers} workers", flush=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    if not a.resume:
        OUT.write_text("")

    def one(g):
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as fh:
            fh.write("".join(json.dumps(r) + "\n" for r in g))
        proc = subprocess.Popen([PY, "-m", "lab.pb1.donor_census", "worker", fh.name], stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL, text=True, cwd=ROOT, env=env)
        n = 0
        for line in proc.stdout:
            if line.startswith("{"):
                with OUT.open("a") as fo:
                    fo.write(line)
                n += 1
        proc.wait()
        os.unlink(fh.name)
        return n

    with ThreadPoolExecutor(a.workers) as ex:
        print(sum(ex.map(one, [g for g in groups if g])), "rows ->", OUT)


def different(r):
    """Structurally different from our class (series circulator pair, hard power on circulator cells)."""
    cs = r["circ_share"] if r["circ_share"] is not None else 0.0
    return (r["series3"] == 0 and cs < 0.3 and r["legs_gt1MW"] >= 2) or (r["legs_gt1MW"] >= 5 and r["n_hard_at_limit"] == 0)


def summary(a):
    rows = [json.loads(l) for l in OUT.read_text().splitlines() if l.strip()]
    q = lambda v: "%.2f [%.2f, %.2f]" % tuple(np.quantile(v, [0.5, 0.25, 0.75])) if len(v) else "-"
    for pool in ("ref", "band", "gt"):
        rs = [r for r in rows if r["pool"] == pool]
        ok = [r for r in rs if "error" not in r]
        if not rs:
            continue
        L = np.array([r["loss"] for r in ok])
        print(f"\n[{pool}] n={len(rs)} errors={len(rs) - len(ok)} topologies={len({r['topology'] for r in ok})} "
              f"feasible={sum(r['feasible'] for r in ok)} loss median={np.median(L):.3f} best={L.min():.3f}")
        for sub, ss in (("all", ok), ("feasible", [r for r in ok if r["feasible"]])):
            print(f"  {sub:8s} " + "  ".join(f"{k}={q([r[k] for r in ss if r[k] is not None])}" for k in
                  ("legs_gt1MW", "legs_gt3MW", "series3", "circ_share", "n_hard_at_limit", "n_gt_1MW")))
        diff = sorted((r for r in ok if different(r)), key=lambda r: r["loss"])
        print(f"  different: {len(diff)} ({sum(r['feasible'] for r in diff)} feasible)")
        for r in diff[:a.list]:
            print(f"    {r['loss']:+.3f} {'F' if r['feasible'] else 'i'} {r['topology']} {r['band']:<14s} "
                  f"l1={r['legs_gt1MW']} l3={r['legs_gt3MW']} s3={r['series3']} cs={r['circ_share'] or 0:.2f} "
                  f"lim={r['n_hard_at_limit']} {r['source'][:60]}")
        for r in rs:
            if "error" in r:
                print("    error:", r["source"][:60], r["error"][:120])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "worker", "summary"])
    ap.add_argument("path", nargs="?")
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--gt-per-band", type=int, default=5)
    ap.add_argument("--gt-broadband", type=int, default=25)
    ap.add_argument("--n-ref", type=int, default=150)
    ap.add_argument("--resume", action="store_true", help="skip designs already in the output")
    ap.add_argument("--list", type=int, default=40)
    a = ap.parse_args()
    _worker(a.path) if a.cmd == "worker" else run(a) if a.cmd == "run" else summary(a)
