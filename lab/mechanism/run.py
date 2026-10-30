"""Run the mechanism probes on a design set; one compressed npz + one JSON summary row per design.

    PYTHONPATH=<differometor-fast>/src .venv/bin/python -m lab.mechanism.run --set t1 --out DIR [--shard 0/3]

Sets: `broadband` (best R3 design per T1 topology + the deepest R3/fac1 designs on other topologies)
and `t1` (band designs of arms A, B, B8, C on the three T1 bands, plus t2A narrow_post_merger).
"""

from __future__ import annotations

import argparse
import json
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

from lab.mechanism import core

DATA = Path(".journal/day-review-20261011/fused2/data")
T1_TOPOS = [
    98591154,
    650941223,
    1211049875,
    1363760596,
    1795982962,
    196619468,
    239637960,
    1410548495,
    791199028,
    1082220220,
]


def _jsonl(path):
    return [json.loads(l) for l in open(path) if l.strip()]


def design_set(name):
    rows = []
    if name == "broadband":
        r3 = _jsonl(DATA / "designs_r3.jsonl")
        fac = [dict(r, src="fac1") for r in _jsonl(DATA / "fac1.jsonl") if r.get("best_bounded")]
        best = {}
        for r in r3 + fac:
            t = int(r["topology_seed"])
            if t not in best or r["best"] < best[t]["best"]:
                best[t] = r
        chosen = [best[t] for t in T1_TOPOS if t in best]
        others = sorted((r for t, r in best.items() if t not in T1_TOPOS), key=lambda r: r["best"])[:10]
        for r in chosen + others:
            arm = "R3" if r.get("src") != "fac1" else "fac1"
            rows.append(
                dict(
                    id=f"bb-{arm}-{r['topology_seed']}",
                    arm=arm,
                    band=None,
                    topology_seed=int(r["topology_seed"]),
                    stored=r["best"],
                    x=r["best_bounded"],
                )
            )
    elif name == "t1":
        for r in _jsonl(DATA / "results" / "galvani-20261020.jsonl"):
            task = r.get("task", "")
            arm = task.split("-")[0]
            if arm not in ("t1A", "t1B", "t1B8", "t1C", "t2A") or r.get("status") != "success":
                continue
            if arm == "t2A" and r.get("band") != "narrow_post_merger":
                continue
            rows.append(
                dict(
                    id=task,
                    arm=arm,
                    band=r["band"],
                    topology_seed=int(r["topology_seed"]),
                    stored=r["best"],
                    x=r["best_bounded"],
                )
            )
    else:
        raise ValueError(name)
    return rows


def analyse(problem, probe, d):
    X, labels = core.ablations(problem, d["x"])
    out = probe(X)
    comps, _ = core.components(problem)
    idx = core.pair_index(problem)
    x = np.asarray(d["x"])
    get = lambda c, q: float(x[idx[(c, q)]]) if (c, q) in idx else None
    base = {k: v[0] for k, v in out.items()}
    comp_rows = [
        dict(
            name=n,
            kind=k,
            power=float(base["comp_power"][i]),
            soft=float(base["comp_soft"][i]),
            R=get(n, "reflectivity"),
            tuning=get(n, "tuning"),
            mass=get(n + "sus", "mass"),
        )
        for i, (n, k, _) in enumerate(comps)
    ]
    lengths = {
        "|".join(c for c, _ in core._members(pr)): float(x[i])
        for i, pr in enumerate(problem.optimization_pairs)
        if core._members(pr)[0][1] == "length"
    }
    abl = [
        dict(
            op=a,
            target=b,
            kind=c,
            loss=float(out["loss"][i]),
            penalty=float(out["penalty"][i]),
            feasible=bool(out["feasible"][i]),
        )
        for i, (a, b, c) in enumerate(labels)
    ]
    summary = dict(
        {k: v for k, v in d.items() if k != "x"},
        topology=problem.topology_string,
        homodyne=bool(problem._homodyne),
        loss=float(base["loss"]),
        penalty=float(base["penalty"]),
        feasible=bool(base["feasible"]),
        components=comp_rows,
        lengths=lengths,
        ablations=abl,
        keys=[f"{repr(pr[0])}|{repr(pr[1])}" for pr in problem.optimization_pairs],  # library keys
        bounds=np.asarray(problem.bounds).tolist(),
        x=[float(v) for v in x],
        spaces=core.spaces(problem, x),
    )
    keep = [i for i, (a, b, _) in enumerate(labels) if a == "base" or b in ("ALL", "LIGHT", "HEAVY")]
    f32 = lambda v: np.asarray(v, np.float32)
    arrays = dict(
        freqs=np.asarray(problem._frequencies).squeeze(),
        target=np.asarray(problem._target_sensitivities).squeeze(),
        total=f32(out["total"]),
        keep=np.array(keep),  # full spectra only for base + rigid rows
        **{k: f32(out[k][keep]) for k in ("q", "a", "f", "signal", "qnoise", "comp_power", "comp_soft", "port_power")},
    )
    return summary, arrays


CLASSES = {
    "tuning": ("tuning",),
    "reflectivity": ("reflectivity",),
    "length": ("length",),
    "mass": ("mass",),
    "source": ("power", "db", "angle"),
}


def class_of(problem):
    return [core._members(pr)[0][1] for pr in problem.optimization_pairs]


def extras(problem, probe, d, bb_x, band_rows):
    """Loss-only cross evaluations on this problem's grid.

    Band group, arm t1A: the broadband design of the same topology as is, and class swaps between
    the two (band design with one parameter class taken from the broadband design and the reverse).
    Broadband group: every band design of this topology evaluated on the broadband grid."""
    rows, labels = [], []
    props = np.array(class_of(problem))
    if d["band"] and d["arm"] == "t1A" and bb_x is not None:
        xb, xr = np.asarray(d["x"]), np.asarray(bb_x)
        rows.append(xr)
        labels.append("broadband_as_is")
        for c, qs in CLASSES.items():
            m = np.isin(props, qs)
            y = xb.copy()
            y[m] = xr[m]
            rows.append(y)
            labels.append(f"band_with_bb_{c}")
            y = xr.copy()
            y[m] = xb[m]
            rows.append(y)
            labels.append(f"bb_with_band_{c}")
    if not d["band"]:
        for r in band_rows:
            rows.append(np.asarray(r["x"]))
            labels.append(f"on_broadband:{r['id']}")
    if not rows:
        return []
    out = probe(np.array(rows))
    return [dict(label=l, loss=float(out["loss"][i]), feasible=bool(out["feasible"][i])) for i, l in enumerate(labels)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", required=True, choices=["broadband", "t1"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--reverse", action="store_true", help="work the queue from the end (extra worker)")
    a = ap.parse_args()
    k, n = (int(v) for v in a.shard.split("/"))
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    bb = {d["topology_seed"]: d for d in design_set("broadband") if d["arm"] == "R3"}
    bands = defaultdict(list)
    for d in design_set("t1"):
        if d["arm"] in ("t1A", "t2A"):
            bands[d["topology_seed"]].append(d)
    groups = defaultdict(list)
    for d in design_set(a.set):
        groups[(d["topology_seed"], d["band"])].append(d)
    keys = sorted(groups, key=lambda g: (g[0], g[1] or ""))[k::n]
    keys = keys[::-1] if a.reverse else keys
    for key in keys:
        todo = [d for d in groups[key] if not (out / f"{d['id']}.json").exists()]
        if not todo:
            continue
        t0 = time.time()
        problem = core.build_problem(*key)
        probe = core.make_probe(problem)
        for d in todo:
            s, arr = analyse(problem, probe, d)
            first = d is todo[0] or d["band"]  # cross-evaluate band designs once per broadband group
            bbx = bb.get(d["topology_seed"], {}).get("x")
            s["extras"] = extras(problem, probe, d, bbx, bands[d["topology_seed"]] if first else [])
            np.savez_compressed(out / f"{d['id']}.npz", **arr)
            (out / f"{d['id']}.json").write_text(json.dumps(s))
            print(f"{d['id']}: stored {d['stored']:+.4f} probe {s['loss']:+.4f} feasible {s['feasible']}", flush=True)
        print(f"group {key}: {len(todo)} designs {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
