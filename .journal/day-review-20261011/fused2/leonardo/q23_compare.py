"""Compare a Leonardo rerun of INIT1 stage A with the Galvani sweep.json: per-donor merit curves and phase timings."""
import json, sys
import numpy as np

g, l = (json.load(open(p)) for p in sys.argv[1:3])
assert g['topology_seed'] == l['topology_seed'] and len(g['rows']) == len(l['rows'])
for k in ('compile_and_raw_s', 's2ft_audition_s', 'sweep_s', 'deep_s'):
    print(f'{k:<18} Galvani {g[k]:8.1f}  Leonardo {l[k]:8.1f}  ratio {l[k] / g[k]:.3f}')
for ck in ('0', '20', '300'):
    a = np.array([r['curve'][ck] for r in g['rows']]); b = np.array([r['curve'][ck] for r in l['rows']])
    d = np.abs(a - b)
    print(f'merit@{ck:<4} |diff| max {d.max():.3e} median {np.median(d):.3e}  best G {a.min():.4f} L {b.min():.4f}')
deep = [k for k in ('1500',) if all(k in r['curve'] for r in g['rows'] if '1500' in r['curve'])]
a = np.sort([r['curve']['1500'] for r in g['rows'] if '1500' in r['curve']])
b = np.sort([r['curve']['1500'] for r in l['rows'] if '1500' in r['curve']])
print(f'best@1500 Galvani {a[0]:.4f} Leonardo {b[0]:.4f}; 8th {a[7]:.4f} {b[7]:.4f}')
print('admitted equal:', [r['entry'] for r in g['rows'] if r['s2ft_admitted']] == [r['entry'] for r in l['rows'] if r['s2ft_admitted']])
