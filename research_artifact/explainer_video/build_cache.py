#!/usr/bin/env python3
"""Link the retained r3diag results the studio reads into .cache/ (gitignored) and write the basin summary.
Run from anywhere; the cache lives beside this file. Sources are the tracked run_data receipts."""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
RAW = os.path.join(ROOT, 'run_data', 'r3diag-20261006', 'raw')
CACHE = os.path.join(HERE, '.cache', 'r3diag-cache')
SETS = {
    'r3diag-20261006': ['w1-c0-N', 'w1-c2-N', 'w1-c4-N', 'w1-c8-N'],
    'r3diag-w4-20261006': ['w5-c2-N', 'w5-c4-N', 'w5-c8-N', 'w6-c1-N', 'w6-c5-N'],
    'r3diag-w8-20261007': ['w8-c2-N.s1', 'w8-c4-N.s1', 'w8-c8-N.s1'],
}
PLATEAU = [i for ids in SETS.values() for i in ids if i != 'w6-c5-N']

def main():
    os.makedirs(CACHE, exist_ok=True)
    for run, ids in SETS.items():
        for i in ids:
            src = os.path.join(RAW, run, 'tasks', i, 'result.json')
            dst = os.path.join(CACHE, i + '.json')
            if os.path.lexists(dst): os.remove(dst)
            os.symlink(src, dst)
    freq = np.logspace(np.log10(20), np.log10(5000), 50); mid = freq >= 190
    curve = lambda i: np.array(json.load(open(os.path.join(CACHE, i + '.json')))['diagnostics']['log10_ratio_by_frequency'])
    mid_n = float(np.mean([curve(i)[mid].mean() for i in PLATEAU])); mid_c6 = float(curve('w6-c5-N')[mid].mean())
    out = dict(plateau_ids=PLATEAU, mid_n=mid_n, mid_c6=mid_c6, gap=mid_n - mid_c6, source='run_data/r3diag-20261006/raw')
    json.dump(out, open(os.path.join(HERE, '.cache', 'learn2design-basin-deep-summary.json'), 'w'), indent=1)
    print(json.dumps(out))

if __name__ == '__main__':
    main()
