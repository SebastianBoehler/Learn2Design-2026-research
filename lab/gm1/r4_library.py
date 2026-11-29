"""GM1 Round 4 libraries: per-case S2fT library files carrying model samples for that case's target topology.

S2fT (fused2/s2ft_base.py) transplants every library entry outside the target's C4 orbit by key, caps the pool at
LIBRARY_CAP by (prior desc, raw merit asc), auditions it and admits at most two entries per topology label. A model
sample is written with the target's own keys, so the transplant is the identity; its label 'gm1:<case>:<k>' is not a
topology string (outside every orbit, skipped by the same-length kick-pool ranking) and unique, so admit()'s
per-topology cap does not bind. Modes:
  augment  lib-v5 entries followed by K samples at prior --prior
  replace  the K samples only
  swap     equal count: lib-v5 with K entries removed at random (seeded per case) plus the same K samples,
           derived from the augment files (`--mode swap --from-dir DIR`, no new sampling)
rep2-long transplants every entry (no cap, no priors), so augment also adds starts; swap keeps the count.
Samples: model-all (R4 and fresh-4 orbits never in training), condition --q, guidance --w, lock_snap decoding.

    .venv/bin/python lab/gm1/r4_library.py --model M.pkl --mode augment --k 512 --out-dir .../r4-libs
"""
import argparse, hashlib, json, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import encoding as E  # noqa: E402
import model as M  # noqa: E402
from data import F2, LIB  # noqa: E402
from sample import target_keys  # noqa: E402


def r4_cases():
    rows = [l.split() for l in (F2 / "r4cases.txt").read_text().splitlines() if l.strip()]
    return [(f"r4-c{r[0]}", int(r[1])) for r in rows]


def samples(p, tmax, keys, target, k, q, w, seed, flow_steps):
    f = np.zeros((tmax, len(E.FEATURES)), np.int32)
    m = np.zeros(tmax, bool)
    f[:len(keys)], m[:len(keys)] = E.features(keys, target), True
    ch = M.sample(p, f, m, k, q, w=w, steps=flow_steps, seed=seed)[:, :len(keys)]
    return np.stack([E.decode(c, keys, lock_snap=True) for c in ch])


def swap(a):
    src, out = Path(a.from_dir), Path(a.out_dir)
    man = json.loads((src / "manifest-augment.json").read_text())
    nbase = len(json.loads(LIB.read_text())["entries"])
    for j, (case, seed) in enumerate(r4_cases()):
        ent = json.loads((src / f"lib-gm1-augment-{case}.json").read_text())["entries"]
        base, new = ent[:nbase], ent[nbase:]
        assert all(e["topology"].startswith("gm1:") for e in new) and len(new) == man["args"]["k"]
        keep = np.sort(np.random.default_rng([a.seed, j]).choice(nbase, size=nbase - len(new), replace=False))
        text = json.dumps(dict(entries=[base[i] for i in keep] + new), sort_keys=True, separators=(",", ":"))
        (out / f"lib-gm1-swap-{case}.json").write_text(text)
        man["cases"][case] = dict(topology_seed=seed, entries=nbase, samples=len(new), dropped=len(new),
                                  sha256=hashlib.sha256(text.encode()).hexdigest())
        print(case, man["cases"][case], flush=True)
    man["swap_seed"] = a.seed
    (out / "manifest-swap.json").write_text(json.dumps(man, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True); ap.add_argument("--out-dir", required=True)
    ap.add_argument("--mode", choices=("augment", "replace", "swap"), required=True); ap.add_argument("--k", type=int, default=512)
    ap.add_argument("--q", type=float, default=-0.8); ap.add_argument("--w", type=float, default=1.0)
    ap.add_argument("--prior", type=float, default=0.1986); ap.add_argument("--seed", type=int, default=2026113000)
    ap.add_argument("--flow-steps", type=int, default=32); ap.add_argument("--from-dir", default="")
    a = ap.parse_args()
    if a.mode == "swap":
        return swap(a)
    p, meta = M.load(a.model)
    base = json.loads(LIB.read_text())["entries"]
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    man = dict(model=a.model, model_sha256=hashlib.sha256(Path(a.model).read_bytes()).hexdigest(), args=vars(a),
               lib=str(LIB.relative_to(F2)), lib_sha256=hashlib.sha256(LIB.read_bytes()).hexdigest(), cases={})
    for j, (case, seed) in enumerate(r4_cases()):
        keys, target = target_keys(seed)
        X = samples(p, meta["tmax"], keys, target, a.k, a.q, a.w, a.seed + j, a.flow_steps)
        new = [dict(topology=f"gm1:{case}:{i}", topology_seed=None, loss=float(a.q), lock_prior=a.prior,
                    source=f"gm1 model sample {i}", kv=dict(zip(keys, map(float, x)))) for i, x in enumerate(X)]
        entries = (base + new) if a.mode == "augment" else new
        text = json.dumps(dict(entries=entries), sort_keys=True, separators=(",", ":"))
        path = out / f"lib-gm1-{a.mode}-{case}.json"
        path.write_text(text)
        man["cases"][case] = dict(topology_seed=seed, target=target, entries=len(entries), samples=len(new),
                                  sha256=hashlib.sha256(text.encode()).hexdigest())
        print(case, man["cases"][case], flush=True)
    (out / f"manifest-{a.mode}.json").write_text(json.dumps(man, indent=1))


if __name__ == "__main__":
    main()
