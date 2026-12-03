"""HX5 same-code noise calibration for global40 (lib-v5) on Galvani A100s, cold clock: the base run twice per stage.

Stages (lab/hx5/hx5_cases.py): screen = 12 development topologies x seed 1 at 1200 s; confirm = tx-c1..c10 x seeds 1, 2
at 1800 s. `ref` is the reference, `null` the same code again. Per pair d = null - ref (final best feasible loss).

    .venv/bin/python lab/hx5/hx5_noise.py        # writes data/hx5-20261129/noise.json and prints it
    from hx5_noise import load, thresholds        # for lab score: the committed numbers

Fields per stage: n_pairs, n_topologies, pair_sd (SD of d over pairs: noise of one paired difference), run_sd
(pair_sd / sqrt 2: noise of one run), topo_sd (SD over topologies of the seed-averaged d), null (paired score of the
same code with bootstrap CI, lab/hx5/hx5_score.paired) and the pre-registered bars: screen gate = min(0, screen null
score); confirm bar = min(0, confirm null score) (a confirm CI must lie entirely below it).
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
DATA = HERE.parents[1] / ".journal/day-review-20261011/fused2/data/hx5-20261129"
OUT = DATA / "noise.json"


def stage_noise(stage):
    import hx5_score as SC
    ref = json.loads((DATA / f"{stage}-ref.json").read_text())["values"]
    nul = json.loads((DATA / f"{stage}-null.json").read_text())["values"]
    keys = [k for k in ref if ref[k] is not None and nul.get(k) is not None]
    d = np.array([nul[k] - ref[k] for k in keys])
    per = {}
    for k, x in zip(keys, d):
        per.setdefault(k.rsplit("-s", 1)[0], []).append(float(x))
    topo = np.array([np.mean(v) for v in per.values()])
    p = SC.paired(nul, ref)
    return dict(n_pairs=len(keys), n_topologies=len(per), missing=sorted(set(ref) - set(keys)),
                ref_mean=float(np.mean([ref[k] for k in keys])), pair_diffs={k: float(x) for k, x in zip(keys, d)},
                pair_sd=float(np.std(d, ddof=1)), run_sd=float(np.std(d, ddof=1) / np.sqrt(2)),
                topo_sd=float(np.std(topo, ddof=1)), max_abs_pair=float(np.max(np.abs(d))),
                null=dict(score=p["score"], ci=p["ci"], deeper=p["deeper"], per_topology=p["per_topology"]),
                bar=min(0.0, p["score"]))


def build():
    rec = dict(method="global40 racing (steered-r14) + S2fTX, lib-v5, CT1 policy global 0.40 / -0.3",
               cluster="Galvani a100-galvani, cold clock", stages={s: stage_noise(s) for s in ("screen", "confirm")},
               rules=dict(screen_gate="screen point estimate < min(0, screen null score)",
                          accept="confirm CI upper end < min(0, confirm null score) and confirm score < incumbent's"))
    OUT.write_text(json.dumps(rec, indent=1))
    return rec


def load():
    return json.loads(OUT.read_text())


def thresholds():
    """{'screen_gate': float, 'confirm_bar': float, 'screen_pair_sd': float, 'confirm_pair_sd': float}."""
    s = load()["stages"]
    return dict(screen_gate=s["screen"]["bar"], confirm_bar=s["confirm"]["bar"], screen_pair_sd=s["screen"]["pair_sd"],
                confirm_pair_sd=s["confirm"]["pair_sd"])


if __name__ == "__main__":
    r = build()
    for st, v in r["stages"].items():
        lo, hi = v["null"]["ci"]
        print(f"{st}: n={v['n_pairs']} pairs/{v['n_topologies']} topologies, ref mean {v['ref_mean']:+.3f}; null "
              f"{v['null']['score']:+.4f} (CI {lo:+.3f} to {hi:+.3f}); pair SD {v['pair_sd']:.4f}, run SD "
              f"{v['run_sd']:.4f}, topology SD {v['topo_sd']:.4f}, max |d| {v['max_abs_pair']:.3f}; bar {v['bar']:+.4f}")
