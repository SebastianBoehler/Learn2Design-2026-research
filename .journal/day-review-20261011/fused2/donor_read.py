"""Evening read of the donor chain (rules predeclared in fable-log, Oct 18 11:30). Run in the cluster root:

    python fused2/donor_read.py            # Galvani sb/ or Ferranti root; prints A1, factory, E1/E3/E4 tables

Pairs: e1/e3 vs fused/runs/s2ftx-cN-SEED (same seed, same hardware); e4 vs e3. Pass = mean delta <= -0.02,
>= 70 % pairs better, no failures; loop continues iff E4 - E3 <= -0.01. A1: v2 better iff admission best merit is lower
on >= 7/10 cases."""
import glob, json, re
from pathlib import Path


def load(pattern):
    out = {}
    for f in glob.glob(pattern):
        try:
            r = json.load(open(f))
        except (OSError, ValueError):
            continue
        out[Path(f).parent.name] = r
    return out


def case_key(name):
    m = re.match(r'[a-z0-9]+-c(\d+)-(.+)$', name)
    return (int(m.group(1)), m.group(2)) if m else None


def paired(new, base, label, gate):
    rows, fails = [], 0
    for name, r in new.items():
        k = case_key(name)
        if k is None:
            continue
        if r.get('status') != 'success' or r.get('best') is None:
            fails += 1
            continue
        b = base.get(k)
        if b is not None:
            rows.append((k, r['best'], b))
    if not rows:
        print(f'{label}: no pairs yet (failures {fails})')
        return None
    d = [x - y for _, x, y in rows]
    mean = sum(d) / len(d)
    frac = sum(x < 0 for x in d) / len(d)
    ok = mean <= gate and frac >= 0.7 and fails == 0
    print(f'{label}: n={len(d)} mean new {sum(r[1] for r in rows)/len(rows):.4f} base {sum(r[2] for r in rows)/len(rows):.4f} '
          f'delta {mean:+.4f} better {frac:.0%} failures {fails} -> {"PASS" if ok else "no pass"}')
    for k, x, y in sorted(rows):
        print(f'    c{k[0]:<2} {k[1]:<11} {x:.4f} vs {y:.4f} ({x - y:+.4f})')
    return mean


def base_of(runs):
    return {case_key(n): r['best'] for n, r in runs.items()
            if case_key(n) and r.get('status') == 'success' and r.get('best') is not None}


def main():
    s2ftx = base_of(load('fused/runs/s2ftx-c*/result.json'))
    a1 = load('fused2/runs/a1-c*/result.json')
    adm = {}
    for n, r in a1.items():
        m = [re.search(r'best merit ([-0-9.e]+)', l) for l in r.get('phase_log', []) if l.startswith('admission')]
        if m and m[0]:
            c, lib = case_key(n)
            adm.setdefault(c, {})[lib] = float(m[0].group(1))
    for lib in ('v2n', 'v2'):  # v2n = neutral prior 0.1986 (the A1 rule); v2 = prior 0.5, superseded at 14:50
        both = {c: v for c, v in adm.items() if 'v1' in v and lib in v}
        if not both:
            continue
        wins = sum(v[lib] < v['v1'] for v in both.values())
        print(f'A1 audition {lib}: lower admission merit than v1 on {wins}/{len(both)} cases '
              f'-> {"better starts" if wins >= 7 and len(both) >= 10 else "not shown"}')
        for c in sorted(both):
            print(f'    c{c:<2} v1 {both[c]["v1"]:.4f}  {lib} {both[c][lib]:.4f}')
    for rnd in (1, 2):
        fac = load(f'fused2/runs/fac{rnd}-*/result.json')
        ok = [r['best'] for r in fac.values() if r.get('status') == 'success' and r.get('best') is not None]
        if fac:
            ok.sort()
            print(f'factory {rnd}: {len(fac)} done, {len(ok)} feasible, best {ok[:3]}, median {ok[len(ok)//2] if ok else None}, '
                  f'<= 0: {sum(x <= 0 for x in ok)}')
    e1 = paired(load('fused2/runs/e1-c*/result.json'), s2ftx, 'E1 lib-v2 vs S2fTX', -0.02)
    e3 = paired(load('fused2/runs/e3-c*/result.json'), s2ftx, 'E3 lib-v3 (factory only) vs S2fTX', -0.02)
    e3runs = base_of(load('fused2/runs/e3-c*/result.json'))
    e4 = paired(load('fused2/runs/e4-c*/result.json'), e3runs, 'E4 lib-v4 vs E3 (round gain)', -0.01)
    if e4 is not None:
        print('donor loop:', 'continue' if e4 <= -0.01 else 'stop')


if __name__ == '__main__':
    main()
