"""MEASURED data and sourced constants. Loaded from retained files; constants carry claim IDs (RESEARCH.md)."""
import json, glob, os
import numpy as np
_HERE = os.path.dirname(os.path.abspath(__file__))
A = os.environ.get('L2D_ARTIFACTS', os.path.join(_HERE, '..', '.cache')) + '/'   # build_cache.py
SIMD = os.path.join(_HERE, '..', 'sim', 'carried')   # longform SIM-FAM / SIM-CUT receipts
LSIM = os.path.join(_HERE, '..', 'sim')
SUMMARY = json.load(open(A + 'learn2design-basin-deep-summary.json'))
FREQ = np.logspace(np.log10(20), np.log10(5000), 50)
U = np.log10(FREQ)

def _j(name): return json.load(open(A + f'r3diag-cache/{name}.json'))
def _curve(name): return np.array(_j(name)['diagnostics']['log10_ratio_by_frequency'])

PLATEAU = np.array([_curve(i) for i in SUMMARY['plateau_ids']])      # 11 x 50   C80
CASE6 = _curve('w6-c5-N')                                             # C80
ONE_RUN_ID = 'w1-c0-N'
ONE_RUN = _curve(ONE_RUN_ID)                                          # C16 C18
ONE_RUN_LOSS = float(_j(ONE_RUN_ID)['best_feasible_loss'])            # 0.4378
MID = FREQ >= 190
MID_N = float(PLATEAU[:, MID].mean()); MID_C6 = float(CASE6[MID].mean()); GAP = MID_N - MID_C6
SQUEEZE_CEIL = float(np.log10(np.sqrt(10)))                           # C42
assert abs(MID_N - SUMMARY['mid_n']) < 1e-3 and abs(MID_C6 - SUMMARY['mid_c6']) < 1e-3
assert abs(ONE_RUN.mean() - ONE_RUN_LOSS) < 1e-3

# laser-scale cut, 13 retained designs (C41)
POWER_CUT = []
for f in sorted(glob.glob(A + 'r3diag-cache/w*.json')):
    d = json.load(open(f)); ps = d['diagnostics']['power_scale']
    base = (1.0, float(d['best_feasible_loss']), True)
    pts = sorted([(p['scale'], float(p['loss']), bool(p['feasible'])) for p in ps] + [base])
    POWER_CUT.append(dict(id=os.path.basename(f)[:-5], case=d['case'], variant=d['variant'], pts=pts))
assert len(POWER_CUT) >= 12 and all(not [p for p in c['pts'] if p[0] == 1.1][0][2] for c in POWER_CUT)
N_POWER_SIMS = sum(len(c['pts']) - 1 for c in POWER_CUT)               # 117 evaluations (base excluded)

# case-6 anytime (C86)
C6_AT = {int(k): float(v) for k, v in _j('w6-c5-N')['at'].items()}
C6_CURVE = np.array(_j('w6-c5-N')['curve'])
C6_PROPS = {k: v['n'] for k, v in _j('w6-c5-N')['diagnostics']['by_property'].items()}   # C31
N_PARAMS = sum(C6_PROPS.values())                                      # 184
assert N_PARAMS == 184

# local SIM (C27, SIM-FAM)
FAM = {}
_fp = os.path.join(SIMD, 'fam.jsonl')
if os.path.exists(_fp):
    for line in open(_fp):
        r = json.loads(line); FAM[r['name']] = r['loss']
SIM_BASE = FAM.get('base', -0.30461951562111667)

# sourced constants ------------------------------------------------------
R2 = dict(score=0.178576, rank=10, of=60)        # C53 README
R3 = dict(score=0.179214, rank=17, of=67)        # C53 HAND/FEED
R1 = dict(score=0.885837, rank=31, of=43)        # C52 EVOL
TOP3 = (-0.540, -0.444, -0.238)                  # C87
RACE = {'Winner': (-0.08, -0.24, -0.35), 'Rank 2': (0.11, 0.05, -0.05), 'N (ours)': (0.50, 0.45, 0.39)}  # C84
PLATEAU_W = (114, 100); CASE6_W = 620            # C83
STARTS = dict(own=0.538, pool=0.330, n4h=0.394)  # C69
PROV = 'r3diag @402217f3'

# local SIM 1D cut: one mirror's tuning (mr12), case-6 reproduction (SIM-CUT)
CUT = []
_cp = os.path.join(SIMD, 'cuts.jsonl')
if os.path.exists(_cp):
    for line in open(_cp):
        r = json.loads(line)
        if r.get('cut') == 'tuning15':
            CUT.append((abs(r['delta_deg']), r['loss'], r['sens'], bool(r['feas'])))
CUT.sort()

# case-6 design values (for "a design is a list of numbers") -----------------
C6_X = np.array(_j('w6-c5-N')['best_bounded'])
_PN = os.path.join(LSIM, 'case6_pairs.json')
C6_NAMES = ([f'{a} · {b}' for a, b in json.load(open(_PN))] if os.path.exists(_PN) else [''] * len(C6_X))   # MEASURED names from UIFOProblem.optimization_pairs

# lesson SIM: straight line between two case-5 designs (SIM-LINE) ---------------
_LS = os.path.join(LSIM, 'line.jsonl')
LINE = []
if os.path.exists(_LS):
    for _l in open(_LS):
        _r = json.loads(_l); LINE.append((float(_r['t_']), float(_r['loss']), bool(_r['feas'])))
LINE.sort()

# October 8-14 measurements (sim/extract_oct14.py -> sim/oct14.json) ------------------------------
OCT = json.load(open(os.path.join(LSIM, 'oct14.json')))
GRID_MIN = OCT['grid_min']
BOARD = OCT['board']                                   # official round-3 leaderboard, 67 rows
RACE_OFF = {k: [tuple(p) for p in v] for k, v in OCT['race_official'].items()}
C2_R3 = OCT['c2_r3_local']['curve']                     # mean best-so-far on GRID_MIN, 20 runs
P2_LC16, P2_L = OCT['p2']['lc16'], OCT['p2']['l']       # 22 paired fresh layouts
ADM = OCT['admissions']; Q = OCT['quoted']
OURS_R3 = [b for b in BOARD if b['id'] == 's_boehler'][0]
assert OURS_R3['rank'] == R3['rank'] and abs(OURS_R3['loss'] - R3['score']) < 1e-3

# official round-3 evaluation count for our N run (simulations per 4 h run), straight from the public CSV
import csv as _csv
_R3 = os.path.join(_HERE, '..', '..', '..', 'competition_data', 'round3', 'leaderboard.csv')
R3_EVALS = int(round(float([r for r in _csv.DictReader(open(_R3)) if r['participant_id'] == 's_boehler'][0]['mean_evaluation_count'])))
