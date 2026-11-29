"""GM1 training driver: train the flow-matching design model on a GM1 dataset (lab/gm1/data.py).

Sampling weight per design 1/sqrt(designs on its C4 orbit), so the HX development topologies with hundreds of run
endpoints do not dominate. A tenth of the orbits (seeded) is held out as a validation split for the flow loss only.

    .venv/bin/python lab/gm1/train.py --data .../train-xf3.json.gz --out .../model-xf3.pkl [--steps 30000]
"""
import argparse, gzip, hashlib, json, sys, time
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import model as M  # noqa: E402
from encoding import orbit_id  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--steps", type=int, default=30000); ap.add_argument("--seed", type=int, default=20261129)
    ap.add_argument("--batch", type=int, default=128); ap.add_argument("--lr", type=float, default=3e-4)
    ap.add_argument("--val-frac", type=float, default=0.1)
    a = ap.parse_args()
    raw = Path(a.data).read_bytes()
    entries = json.loads(gzip.decompress(raw))["entries"]
    orb = [orbit_id(e["topology"]) for e in entries]
    names = sorted(set(orb))
    rng = np.random.default_rng(a.seed)
    val_orbits = set(rng.choice(names, size=max(1, int(a.val_frac * len(names))), replace=False)) if a.val_frac else set()
    tr = [i for i, o in enumerate(orb) if o not in val_orbits]
    va = [i for i, o in enumerate(orb) if o in val_orbits]
    tmax = max(len(e["kv"]) for e in entries)
    data = M.pack([entries[i] for i in tr], tmax)
    val = M.pack([entries[i] for i in va], tmax) if va else None
    cnt = Counter(orb[i] for i in tr)
    w = np.array([1.0 / np.sqrt(cnt[orb[i]]) for i in tr])
    t0 = time.time()
    log = open(a.out.replace(".pkl", "-train.jsonl"), "w")

    def emit(row):
        row["seconds"] = round(time.time() - t0, 1)
        print(json.dumps(row), flush=True)
        log.write(json.dumps(row) + "\n"); log.flush()

    emit(dict(train=len(tr), val=len(va), orbits=len(names), val_orbits=len(val_orbits), tmax=tmax))
    p, hist = M.train(data, w, a.steps, seed=a.seed, batch=a.batch, lr=a.lr, log=emit, val=val)
    meta = dict(data=a.data, data_sha256=hashlib.sha256(raw).hexdigest(), steps=a.steps, seed=a.seed, batch=a.batch,
                lr=a.lr, tmax=tmax, train=len(tr), val=len(va), val_orbits=sorted(val_orbits), hist=hist,
                model_sha256=hashlib.sha256(Path(M.__file__).read_bytes()).hexdigest())
    M.save(p, a.out, meta)
    emit(dict(saved=a.out))


if __name__ == "__main__":
    main()
