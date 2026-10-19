"""Per-design tolerance from sensitivity_designs.py output (rule predeclared in fable-log, Oct 19 15:20).

Tolerance of a family (static: relative/logit error; phase: degrees) = the largest perturbation size at which >= 90 %
of the perturbed designs stay feasible and the max |delta loss| <= 0.01; 0 if even the smallest size fails.

    python tolerance_report.py sens.jsonl [more.jsonl] [--out tolerances.jsonl]
"""
import argparse, json, re
from collections import Counter


def tolerance(row, family, feas_min=0.9, dloss_max=0.01):
    sizes = sorted({float(m.group(1)) for k in row for m in [re.match(rf'feasfrac_{family}_(.+)$', k)] if m})
    tol = 0.0
    for eps in sizes:
        key = f'{family}_{eps:g}'
        if row[f'feasfrac_{key}'] >= feas_min and row[f'dmax_{key}'] <= dloss_max:
            tol = eps
        else:
            break
    return tol


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('files', nargs='+'); ap.add_argument('--out', default=None)
    a = ap.parse_args()
    rows = [json.loads(l) for f in a.files for l in open(f) if l.strip()]
    out = [dict(source=r['source'], topology_seed=r['topology_seed'], loss=r['loss'],
                tol_static=tolerance(r, 'static'), tol_phase=tolerance(r, 'phase')) for r in rows]
    if a.out:
        with open(a.out, 'w') as fh:
            fh.writelines(json.dumps(o) + '\n' for o in out)
    print(f'{len(out)} designs')
    for fam in ('static', 'phase'):
        c = Counter(o[f'tol_{fam}'] for o in out)
        print(f'tolerance {fam}:', ', '.join(f'{k:g}: {c[k]}' for k in sorted(c)))
    deep = sorted(out, key=lambda o: o['loss'])[:10]
    print('deepest 10 (loss, tol_static, tol_phase):', [(round(o['loss'], 3), o['tol_static'], o['tol_phase']) for o in deep])


if __name__ == '__main__':
    main()
