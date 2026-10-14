#!/usr/bin/env python3
"""Extract the October 8-14 measurements the film plots into sim/oct14.json (tracked, small).
Sources: official round-3 data (competition_data/round3), local 4 h run curves and the donor-admission log
(.journal/day-review-20261011/tools, gitignored in this checkout). Quoted constants carry their source."""
import csv, json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
R3 = os.path.join(ROOT, 'competition_data', 'round3')
J = os.path.join(ROOT, '.journal', 'day-review-20261011')
GRID = [5, 10, 15, 20, 30, 45, 60, 90, 120, 150, 180, 210, 240]

def rows(p): return list(csv.DictReader(open(p)))

def runs(name, seeds=None):
    out = []
    for line in open(os.path.join(J, 'tools', name)):
        r = json.loads(line)
        if r.get('curve') and r['status'] == 'success' and (seeds is None or r['topology_seed'] in seeds):
            out.append(r)
    return out

def best_at(r, m):
    v = [b for s, b in r['curve'] if s <= m * 60]
    return min(v) if v else r['curve'][0][1]

def mean_curve(rs): return [round(float(np.mean([best_at(r, m) for r in rs])), 4) for m in GRID]

def main():
    lb = rows(os.path.join(R3, 'leaderboard.csv'))
    board = [dict(rank=int(r['rank']), id=r['participant_id'], loss=round(float(r['mean_feasible_loss']), 4),
                  sem=round(float(r['score_sem']), 4)) for r in lb]
    cp = rows(os.path.join(R3, 'checkpoint_summary.csv'))
    race = {}
    for pid in ('judewallis', 'giannischalk', 'seament', 's_boehler'):
        pts = [(float(r['elapsed_minutes']), float(r['mean_best_feasible_loss'])) for r in cp if r['participant_id'] == pid]
        race[pid] = sorted(pts)
    seeds = {int(r['topology_seed']) for r in rows(os.path.join(R3, 'seeds.csv'))}
    c2 = runs('C2-s12.jsonl', seeds)
    lc16, l = runs('malLC16p2.jsonl'), runs('malLp2.jsonl')
    paired = sorted({r['topology_seed'] for r in lc16} & {r['topology_seed'] for r in l})
    lc16 = [r for r in lc16 if r['topology_seed'] in paired]; l = [r for r in l if r['topology_seed'] in paired]
    adm = json.load(open(os.path.join(J, 'tools', 'scratch-carryover', 'adm_records.json')))
    locks = {}
    for a in adm: locks[a['e']] = locks.get(a['e'], 0) + int(a['lock'])
    per_entry = sorted(locks.values(), reverse=True)
    dl = np.array([a['dl'] for a in adm]); lk = np.array([a['lock'] for a in adm], float)
    edges = [-0.9, -0.5, -0.4, -0.3, -0.2, 0.0]
    depth = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (dl >= lo) & (dl < hi)
        depth.append(dict(lo=lo, hi=hi, n=int(m.sum()), rate=round(float(lk[m].mean()), 4) if m.any() else None))
    out = dict(
        grid_min=GRID, board=board, race_official=race,
        c2_r3_local=dict(n=len(c2), curve=mean_curve(c2), src='tools/C2-s12.jsonl filtered to round-3 topology seeds'),
        p2=dict(n=len(paired), lc16=mean_curve(lc16), l=mean_curve(l), src='tools/malLC16p2.jsonl, malLp2.jsonl, paired topologies'),
        admissions=dict(n=len(adm), runs=len({a['run'] for a in adm}), locks=int(lk.sum()), entries_used=len(locks),
                        locks_per_entry=per_entry, depth_bins=depth, src='tools/scratch-carryover/adm_records.json'),
        quoted=dict(  # debate4/first-principles.md, debate3/datamine.md, fable-log Oct 13 23:20, handoff Oct 14
            lock_buckets=[('< 30 min', 88, -0.368), ('30–60 min', 49, -0.306), ('60–120 min', 19, -0.235)],
            post_lock=[(10, -0.10), (30, -0.16), (60, -0.21), (120, -0.27), (180, -0.31)],
            median_first_lock_min=8.1, lean_lock=(0.15, 0.33), busy_lock=(0.03, 0.16), depth_auc=0.69,
            library_entries=800, library_topologies=237, ceiling=(-0.75, -0.95), squeeze_db=17,
            ladder=[('Round 1', 'Aug', 'one Adam walker', 0.886, 'official'),
                    ('Round 2', 'Sep', 'public donor recipe', 0.179, 'official'),
                    ('Round 3', 'Sep', 'N: donors + 16 walkers', 0.179, 'official'),
                    ('C2', 'Oct 12', 'own deep library', -0.309, 'local re-run, round-3 layouts'),
                    ('LC16', 'Oct 14', 'rotated library + priors', -0.372, 'local, 22 fresh layouts')]),
    )
    json.dump(out, open(os.path.join(HERE, 'oct14.json'), 'w'), indent=1)
    print('board', len(board), 'c2', len(c2), out['c2_r3_local']['curve'][-1], 'p2', len(paired), out['p2']['lc16'][-1], out['p2']['l'][-1])
    print('adm', out['admissions']['n'], 'locks', out['admissions']['locks'], 'top25 share', round(sum(per_entry[:25]) / lk.sum(), 3))
    print('depth', depth)

if __name__ == '__main__':
    main()
