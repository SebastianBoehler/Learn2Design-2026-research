"""MEASURED data, loaded straight from the repo cache. Nothing hand-typed except provenance."""
import json, os
import numpy as np

A = '/workspace/artifacts/'
SUMMARY = json.load(open(A + 'learn2design-basin-deep-summary.json'))
FREQ = np.logspace(np.log10(20), np.log10(5000), 50)          # 50 log-spaced, 20 Hz-5 kHz
U = np.log10(FREQ)

def _curve(name):
    return np.array(json.load(open(A + f'r3diag-cache/{name}.json'))['diagnostics']['log10_ratio_by_frequency'])

PLATEAU = np.array([_curve(i) for i in SUMMARY['plateau_ids']])  # 11 x 50
CASE6 = _curve('w6-c5-N')                                         # case 6, loss -0.3046
ONE_RUN_ID = 'w1-c0-N'                                            # case 1, loss +0.4378
ONE_RUN = _curve(ONE_RUN_ID)
ONE_RUN_LOSS = float(json.load(open(A + f'r3diag-cache/{ONE_RUN_ID}.json'))['best_feasible_loss'])

MID = FREQ >= 190
MID_N = float(PLATEAU[:, MID].mean())      # +0.447
MID_C6 = float(CASE6[MID].mean())           # -0.569
GAP = MID_N - MID_C6                        # 1.016
SQUEEZE_CEIL = float(np.log10(np.sqrt(10)))  # 0.5

# official / stated facts (from learn2design-glance.md / brief)
R2 = dict(submission=213, score=0.1786, rank=10, of=60)
PROV = 'r3diag @402217f3'

assert abs(MID_N - SUMMARY['mid_n']) < 1e-3 and abs(MID_C6 - SUMMARY['mid_c6']) < 1e-3
assert abs(ONE_RUN.mean() - ONE_RUN_LOSS) < 1e-3

def voyager_schematic(u):
    """SCHEMATIC absolute noise shape for the reference (log10 units, arbitrary offset).
    Only used in beat 3; divides out exactly in beat 4."""
    u = np.asarray(u, float)
    return 0.55 * (u - 2.35) ** 2 + 1.25 * np.exp(-(u - np.log10(20)) * 5.0)
