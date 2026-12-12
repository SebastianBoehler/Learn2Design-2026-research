"""Funnel test on saved endpoints: do deeper lanes lie closer to the best lane and to each other?

Three spaces, none needs the evaluator: normalised box coordinates of reflectivity, mass, length, power
and squeezing (phases left out), the pattern of box faces (Hamming distance on lower / interior / upper),
and, where ``ports-*.npz`` exists, the log port-power pattern. Per run and space:
  fdc        rank correlation of a lane's loss with its distance to the best lane (positive = funnel);
  fdc_other  the same with distances to the best lane of another run on the same topology (--reference);
  closeness  mean pairwise distance among the deepest quarter over that among all lanes (below 1 = big
             valley), with the mean and SD of the same ratio under 2,000 permutations of the losses.

  .venv/bin/python -m lab.valley_next.transfer.funnel --out OUT.json [--ports DIR] RESULT_JSON[=REFERENCE_JSON] ...
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from lab.valley_next.transfer.boxfaces import BOX, EDGE, unit
from lab.valley_next.transfer.ports import spearman


def spaces(result, min_queries):
    props = ["length" if "length" in key else key.split("|")[-1].strip("'") for key in result["optimization_keys"]]
    lanes = [e for e in result["lanes"] if e["best_bounded"] is not None and e["best_loss"] is not None
             and e["queries"] >= min_queries]
    x = np.array([e["best_bounded"] for e in lanes])
    u = np.hstack([np.clip(unit(x[:, [p == prop for p in props]], prop), 0, 1) for prop in BOX])
    face = np.hstack([u[:, :sum(props.count(p) for p in ("reflectivity", "length", "mass"))]])
    bits = np.where(face < EDGE, -1, np.where(face > 1 - EDGE, 1, 0))
    return np.array([e["lane"] for e in lanes]), np.array([e["best_loss"] for e in lanes]), dict(box=u, faces=bits)


def distances(a, b, kind):
    if kind == "faces":
        return (a[:, None, :] != b[None, :, :]).mean(axis=2)
    return np.sqrt(((a[:, None, :] - b[None, :, :]) ** 2).mean(axis=2))


def closeness(d, loss, rng, draws=2000):
    k = max(3, len(loss) // 4)
    upper = np.triu_indices(len(loss), 1)
    everything = d[upper].mean()

    def ratio(order):
        top = order[:k]
        return d[np.ix_(top, top)][np.triu_indices(k, 1)].mean() / everything

    null = np.array([ratio(rng.permutation(len(loss))) for _ in range(draws)])
    return dict(deepest=k, ratio=float(ratio(np.argsort(loss))), null_mean=float(null.mean()), null_sd=float(null.std()))


def analyse(path, reference, ports, min_queries, rng):
    result = json.loads(path.read_text())
    lane, loss, table = spaces(result, min_queries)
    run = f"{path.parent.parent.name}__{path.parent.name}"
    if ports and (ports / f"ports-{run}.npz").exists():
        saved = np.load(ports / f"ports-{run}.npz")
        index = {int(k): i for i, k in enumerate(saved["lane"])}
        if all(int(k) in index for k in lane):
            table["ports"] = np.clip(saved["log10_ratio"][[index[int(k)] for k in lane]], -3, 0.01)
    other = None
    if reference:
        ref = json.loads(reference.read_text())
        _, ref_loss, ref_table = spaces(ref, min_queries)
        other = {k: v[[int(np.argmin(ref_loss))]] for k, v in ref_table.items()}
    best = int(np.argmin(loss))
    rest = np.arange(len(loss)) != best
    out = dict(run=run.replace("__", "/"), starts=result["config"].get("starts") or "donors", lanes=len(loss),
               min_queries=min_queries, best=float(loss[best]), spaces={})
    for kind, values in table.items():
        d = distances(values, values, kind)
        row = dict(fdc=spearman(d[best][rest], loss[rest]), closeness=closeness(d, loss, rng),
                   mean_distance=float(d[np.triu_indices(len(loss), 1)].mean()))
        if other is not None and kind in other:
            row["fdc_other"] = spearman(distances(values, other[kind], kind)[:, 0], loss)
        out["spaces"][kind] = row
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--ports", type=Path)
    p.add_argument("--min-queries", type=int, default=2000)
    p.add_argument("results", nargs="+")
    a = p.parse_args(argv)
    rng = np.random.default_rng(0)
    rows = []
    for item in a.results:
        path, _, reference = item.partition("=")
        rows.append(analyse(Path(path), Path(reference) if reference else None, a.ports, a.min_queries, rng))
        r = rows[-1]
        print(r["run"], r["starts"], r["lanes"], {k: {"fdc": round(v["fdc"], 2), "fdc_other": round(v.get("fdc_other", np.nan), 2),
              "close": round(v["closeness"]["ratio"], 2), "null": f'{v["closeness"]["null_mean"]:.2f}±{v["closeness"]["null_sd"]:.2f}'}
              for k, v in r["spaces"].items()}, flush=True)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main()
