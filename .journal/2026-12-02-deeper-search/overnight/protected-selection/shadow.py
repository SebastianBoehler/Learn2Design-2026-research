"""Generate a protected slate from pre-decision checkpoint data only."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.special import expit, logit

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber


def physical_features(logits, pairs, bounds):
    lb, ub = np.asarray(bounds)
    unit = expit(logits)
    x = lb + (ub - lb) * unit
    kinds = [pair[-1] if isinstance(pair[-1], str) else pair[-1][-1] for pair in pairs]
    groups = []
    for kind in sorted(set(kinds)):
        mask = np.array([k == kind for k in kinds])
        points = x[:, mask]
        if kind in {"tuning", "angle"}:
            angle = 2 * np.deg2rad(points)
            value = np.concatenate((np.sin(angle), np.cos(angle)), axis=1)
        elif kind == "reflectivity":
            value = logit(np.clip(points, 1e-12, 1 - 1e-12)) / 27.64
        elif kind in {"length", "mass"}:
            value = (np.log(points) - np.log(lb[mask])) / np.log(ub[mask] / lb[mask])
        else:
            value = unit[:, mask]
        groups.append(value / np.sqrt(value.shape[1]))
    return np.concatenate(groups, axis=1)


def propose(step20, early, vectors):
    valid = np.isfinite(early) & (early < 1000)
    order = [int(i) for i in np.argsort(early, kind="stable") if valid[i]]
    if len(order) < 20:
        raise ValueError("insufficient feasible rows for matched protected proposals")
    protected = order[:12]
    rejects = order[16:]
    comparable = [i for i in rejects if np.isfinite(step20[i]) and step20[i] < 1000]
    progress = sorted(comparable, key=lambda i: (-(step20[i] - early[i]), i))[:2]
    if len(progress) != 2:
        raise ValueError("insufficient comparable rejected rows for progress slots")
    selected = protected + progress
    half = len(rejects) // 2
    coverage = []
    for pool in (rejects[:half], rejects[half:]):
        eligible = [i for i in pool if i not in selected]
        far = min(eligible, key=lambda i: (-np.linalg.norm(vectors[selected] - vectors[i], axis=1).min(), i))
        coverage.append(far)
        selected.append(far)
    assert len(set(selected)) == len(selected) == 16 and selected[:12] == protected
    return dict(ids=selected, protected=protected, progress=progress, coverage=coverage,
                early_rank={str(i): j + 1 for j, i in enumerate(order)})


def main():
    from dfbench.problems import UIFOProblem

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("checkpoint", type=Path)
    ap.add_argument("case_input", type=Path)
    ap.add_argument("out", type=Path)
    args = ap.parse_args()
    cfg = json.loads(args.case_input.read_text())
    digest = hashlib.sha256(args.checkpoint.read_bytes()).hexdigest()
    if digest != cfg["checkpoint_sha256"]:
        raise ValueError("checkpoint hash differs from frozen input")
    p = UIFOProblem(size=3, topology_seed=cfg["seed"])
    if p.topology_string != cfg["topology"]:
        raise ValueError("topology identity mismatch")
    with np.load(args.checkpoint, allow_pickle=False) as rec:
        vectors = physical_features(rec["best_logits"], p.optimization_pairs, p.bounds)
        if not np.isfinite(vectors).all():
            raise ValueError("nonfinite physical features")
        row = propose(rec["step20"], rec["best"], vectors)
        assert row["protected"] == rec["audition"][:12].tolist()
        row.update(checkpoint_sha256=digest, topology_seed=cfg["seed"], audition=rec["audition"].tolist(),
                   slope=rec["slope"].tolist(), source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    write_json_durable_no_clobber(args.out, row)
    print("Selected", row["ids"], "new ranks", [row["early_rank"][str(i)] for i in row["ids"][12:]])


if __name__ == "__main__":
    main()
