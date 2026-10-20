"""Shuffled-donor control library (Oct 20, transfer-testbed control): every donor keeps its topology, loss, prior
and the multiset of values per property, but the values are randomly permuted among that donor's keys of the same
property. Per-property marginals survive; the design's spatial structure is destroyed.

    python shuffle_library.py IN.json OUT.json [--seed 20261020]
"""
import argparse, hashlib, json
from collections import defaultdict

import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('--seed', type=int, default=20261020)
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    lib = json.load(open(a.src))
    for e in lib['entries']:
        by = defaultdict(list)
        for k in e['kv']:
            by[k.split('|', 1)[1]].append(k)
        kv = {}
        for keys in by.values():
            vals = [e['kv'][k] for k in keys]
            for k, j in zip(keys, rng.permutation(len(keys))):
                kv[k] = vals[j]
        e['kv'] = kv
        e['shuffled'] = True
    text = json.dumps(lib, sort_keys=True, separators=(',', ':'))
    open(a.out, 'w').write(text)
    print(a.out, len(lib['entries']), hashlib.sha256(text.encode()).hexdigest()[:16])


if __name__ == '__main__':
    main()
