"""Donor library for O2: archive JSONL -> mirror-augmented entries -> prior ranking -> start latents.

Prior = L1 distance between the donor's channel pair and the target pair (nm). The shuffled
control keeps every donor's identity, prior and pixel-value multiset but permutes its free
(non-border) pixels, mirroring `.journal/day-review-20261011/fused2/shuffle_library.py`.
"""
from __future__ import annotations

import glob
import hashlib
import json
import os

import numpy as np

from . import problem as P

SHUFFLE_SEED = 20261020


def load_archive(path: str) -> list[dict]:
    """A JSONL file or a directory of *.jsonl shards written by factory.py."""
    files = sorted(glob.glob(os.path.join(path, "*.jsonl"))) if os.path.isdir(path) else [path]
    rows = []
    for f in files:
        with open(f) as fh:
            rows += [json.loads(line) for line in fh if line.strip()]
    return rows


def library_sha(rows: list[dict]) -> str:
    text = json.dumps(sorted(rows, key=lambda r: (r["lam1_nm"], r["lam2_nm"])), sort_keys=True)
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def entries(rows: list[dict], mirror: bool = True, min_metric: float | None = None) -> list[dict]:
    out = []
    for r in rows:
        if min_metric is not None and r["best_metric"] < min_metric:
            continue
        rho = P.unpack(r["design_hex"], r["shape"])
        lam = (float(r["lam1_nm"]), float(r["lam2_nm"]))
        out.append({"lam": lam, "rho": rho, "metric": r["best_metric"], "label": f"donor:{lam[0]:.0f}x{lam[1]:.0f}"})
        if mirror:
            out.append({"lam": (lam[1], lam[0]), "rho": P.mirror(rho), "metric": r["best_metric"],
                        "label": f"donor:{lam[0]:.0f}x{lam[1]:.0f}:mirror"})
    return out


def ranked(lib: list[dict], target, exclude_self: bool = True) -> list[dict]:
    t = (float(target[0]), float(target[1]))

    def prior(e):
        return abs(e["lam"][0] - t[0]) + abs(e["lam"][1] - t[1])

    pool = [e for e in lib if not (exclude_self and prior(e) == 0)]
    return sorted(pool, key=lambda e: (prior(e), -e["metric"], e["label"]))


def shuffle_free_pixels(rho: np.ndarray, sd, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    free = ~(np.asarray(sd.fixed_solid) | np.asarray(sd.fixed_void))
    out = np.array(rho, copy=True)
    vals = out[free]
    out[free] = vals[rng.permutation(vals.size)]
    return out


def shuffled(lib: list[dict], sd) -> list[dict]:
    out = []
    for e in lib:
        seed = SHUFFLE_SEED + int(hashlib.sha256(e["label"].encode()).hexdigest()[:8], 16) % 10**6
        out.append({**e, "rho": shuffle_free_pixels(e["rho"], sd, seed), "label": e["label"] + ":shuffled"})
    return out
