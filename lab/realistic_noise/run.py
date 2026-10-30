"""Evaluate designs and the Voyager reference under realistic-loss variants; one npz per design (Oct 21).

    PYTHONPATH=.:<differometor-fast>/src .venv/bin/python -m lab.realistic_noise.run --out DIR [--shard 0/4]

Per design and per variant (optical loss per mirror/beamsplitter, squeezer injection loss) the npz holds
the GW response T, quantum noise q, vacuum (shot-noise) level, laser amplitude/frequency terms and the
displacement gain |g_M| of every suspended optic, plus masses and adjacent space lengths. Detection
efficiency and the classical displacement budget are applied afterwards (analyse.py), so every scenario
of the note is a post-processing of these arrays.
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

from lab.realistic_noise import model as M

RESULTS = Path(".journal/day-review-20261011/fused2/data/results/galvani-20261021.jsonl")
BANDS = ("29_166", "supernova", "post_merger")
INJ = 0.10  # squeezer injection loss (fraction of power)


def inj_db(loss=INJ):
    """Pure squeezing with the squeezed-quadrature variance of `db` behind `loss` (anti-squeezing underestimated)."""
    return lambda db: -10 * np.log10((1 - loss) * 10 ** (-db / 10) + loss)


# variant: (loss per mirror/beamsplitter, squeezer injection loss); loss-only sweep "l10".."l20"; "v10" pygwinc-Voyager-like
VARIANTS = {
    "comp": (5e-6, None),
    "loss": (30e-6, None),
    "inj": (5e-6, INJ),
    "real": (30e-6, INJ),
    "l10": (10e-6, None),
    "l15": (15e-6, None),
    "l20": (20e-6, None),
    "v10": (10e-6, 0.05),
}


def design_set():
    rows = [json.loads(l) for l in open(RESULTS) if l.strip()]
    ok = [r for r in rows if r.get("status") == "success" and r.get("best_bounded")]
    out, seen = [], set()
    broad = sorted(
        (r for r in ok if r.get("band") is None and not r["task"].startswith("rob")), key=lambda r: r["best"]
    )
    for r in broad:
        if r["topology_seed"] not in seen and len(seen) < 10:
            seen.add(r["topology_seed"])
            out.append(dict(r, group="deep"))
    out += [dict(r, group="rob0.9") for r in ok if r["task"].startswith("rob0.9")]
    for band in BANDS:
        cand = sorted(
            (r for r in ok if r.get("band") == band and r["task"].split("-")[0] in ("t1A", "t2A")),
            key=lambda r: r["best"],
        )
        topo = set()
        for r in cand:
            if r["topology_seed"] not in topo and len(topo) < 3:
                topo.add(r["topology_seed"])
                out.append(dict(r, group=f"band:{band}"))
    return [
        dict(
            id=r["task"],
            group=r["group"],
            band=r.get("band"),
            topology_seed=int(r["topology_seed"]),
            stored=float(r["best"]),
            x=r["best_bounded"],
        )
        for r in out
    ]


def problem_for(topology_seed, band):
    if band:
        from differometor_fast.grids import make_uifo_problem
        from differometor_fast.uifo import resolve_grid

        return make_uifo_problem(resolve_grid(band), size=3, topology_seed=int(topology_seed))
    from dfbench.problems import UIFOProblem

    return UIFOProblem(size=3, topology_seed=int(topology_seed))


def evaluate(model, x):
    out = {}
    for v, (loss, inj) in VARIANTS.items():
        e = model.evaluate(x, loss=loss, sq_db=inj_db(inj) if inj else None)
        g = model.mirror_gain(e["t"], x)
        out.update({f"{v}/{k}": e[k] for k in ("T", "q", "vac", "a", "f")})
        out[f"{v}/gain"] = np.array([g[m["name"]] for m in model.mirrors])
    return out


def save(path, model, x, arrays, meta):
    masses, adj = model.masses(x), model.adjacent_length(x)
    names = [m["name"] for m in model.mirrors]
    np.savez_compressed(
        path.parent / f"{path.name}.npz",
        freqs=model.freqs,
        names=np.array(names),
        masses=np.array([masses[n] for n in names]),
        adjacent=np.array([adj[n] for n in names]),
        **arrays,
    )
    (path.parent / f"{path.name}.json").write_text(json.dumps(meta))  # ids contain dots (rob0.9-...)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--shard", default="0/1")
    a = ap.parse_args()
    k, n = (int(v) for v in a.shard.split("/"))
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    groups = {}
    for d in design_set():
        groups.setdefault((d["topology_seed"], d["band"]), []).append(d)
    keys = sorted(groups, key=lambda g: (g[1] or "", g[0]))
    refs = sorted({g[1] or "broadband" for g in keys})
    for i, band in enumerate(refs):  # Voyager reference per grid, shard-local
        if i % n != k or (out / f"voyager-{band}.json").exists():
            continue
        p = problem_for(keys[0][0], None if band == "broadband" else band)
        vm = M.for_voyager(p._frequencies)
        target = np.asarray(p._target_sensitivities).squeeze()
        save(
            out / f"voyager-{band}",
            vm,
            np.zeros(0),
            evaluate(vm, np.zeros(0)),
            dict(id=f"voyager-{band}", band=band, target=target.tolist()),
        )
        print(f"voyager {band} done", flush=True)
    for key in keys[k::n]:
        todo = [d for d in groups[key] if not (out / f"{d['id']}.json").exists()]
        if not todo:
            continue
        t0 = time.time()
        p = problem_for(*key)
        model = M.for_problem(p)
        for d in todo:
            x = np.asarray(d["x"], float)
            arrays = evaluate(model, x)
            ref = np.asarray(p._target_sensitivities).squeeze()
            comp = np.sqrt(arrays["comp/q"] ** 2 + arrays["comp/a"] ** 2 + arrays["comp/f"] ** 2) / arrays["comp/T"]
            plain = float(np.mean(np.log10(comp / ref)))  # competition loss in this model (cf. stored)
            meta = {kk: v for kk, v in d.items() if kk != "x"}
            meta.update(plain=plain, topology=p.topology_string, homodyne=bool(p._homodyne), x=list(map(float, x)))
            save(out / d["id"], model, x, arrays, meta)
            print(f"{d['id']}: stored {d['stored']:+.4f} model {plain:+.4f} {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
