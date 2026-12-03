# Offline branch retention replay

The minute-60 learned selector kept the four-hour winning branch in 39 of
50 SPRINGFIRST2 runs. Best feasible loss to date and a two-minute audition each
kept it in 38. The gain came from one run. In the earlier, pre-halving replay,
the audition kept eight more winners than the learned selector.

## Comparison

All 50 successful four-hour SPRINGFIRST2 runs with retained histories under the
October 11 deployments entered the replay. They cover 33 target rotation orbits
and 50 distinct orbit and optimizer-seed pairs. The extractor checked each
history hash, the common recorded package hash, clock coverage, feasibility
flags, the decoded survivor minima, and agreement with the recorded run minimum.
The [existing chain decoder](../../.journal/day-review-20261011/lockacct/REPORT.md)
maps batched rows to optimizer branches before and after the 48-minute halving.

The main decision keeps two of the eight surviving branches at minute 60.
The current-loss baseline ranks branches by their best feasible loss so far.
The audition baseline receives two more recorded minutes of optimization for
all branches and ranks by best feasible loss through minute 62. The evaluation
window starts after minute 62 and ends at four hours. Its winner was also the
actual four-hour run winner in all 50 runs. The earlier check keeps four of all
16 branches at minute 24 and measures their recorded outcomes after minute 26
through minute 47, while all 16 still have observed continuations.

A fixed histogram gradient-boosted model predicts the rank of each branch's
best feasible loss in the next evaluation slice. The training slice ends at
minute 90 for the main check and minute 47 for the earlier check. Every held-out
target orbit is absent from its training fold. The score uses feasible loss
history, recent gains, feasibility, start family, resonance and reflectivity
from the saved parameters, and injected laser power. The archives lack
intracavity power margins. The [protocol](../../.journal/2026-11-18-branch-replay/protocol.md)
records the choices fixed before model fitting.

## Results

Regret is the best later feasible loss among the kept branches minus the
best later feasible loss in the entire pool. Lower is better. Every
selection retained a branch with a later feasible observation.

| Selector | 60 min, top 2 of 8, four-hour winner | Mean regret | 24 min, top 4 of 16, 47-min winner | Mean regret |
|---|---:|---:|---:|---:|
| Best feasible loss to date | 38/50 | 0.0274 | 34/50 | 0.0554 |
| Latest evaluation, feasible first | 30/50 | 0.0764 | 34/50 | 0.0468 |
| Two-minute audition | 38/50 | 0.0274 | 45/50 | 0.0131 |
| Learned score | 39/50 | 0.0250 | 37/50 | 0.0389 |
| Learned score with the two-minute audition | 38/50 | 0.0274 | 45/50 | 0.0124 |

- The primary learned score rescued one winner missed by both baselines and
  lost none they kept. Its equal-orbit recall difference was **+1.5 percentage
  points** with a descriptive 95% orbit-bootstrap interval of **0.0 to +4.5**.
  Both baselines kept the same pair on 49 of 50 runs. The case that changed
  winner retention was topology seed `1026914109`, optimizer seed
  `2026101202`. The learned score kept branch 8. The audition missed it and
  incurred 0.1102 regret on that run.
- At minute 60 the learned score tied the audition for top-one retention
  (28/50). It also tied for top-four retention (45/50), with higher mean
  regret. Directly training on four-hour outcomes retained 40/50 in the
  top two, with slightly higher regret than the two baselines (0.0278).
- At minute 24 the audition rescued eight winners missed by the learned
  score and lost none it kept. The learned score's equal-orbit recall
  difference against the audition was **−13.6 points**, with a descriptive
  95% interval of **−25.8 to −4.5**.

The primary score has a small late-selection signal on this archive. The
sensitivity checks and earlier panel give little reason to replace the short
audition with this model. This replay observes the incumbent's continuations.
Early-pruned branches have no four-hour labels, and keeping different
branches would change the optimizer's actual batch and wall-time allocation.
The two-minute lead for the learned model is an information difference in
the replay. Its effect on end-to-end runtime and endpoint loss is unmeasured.

## Reproduction

Run both commands from the repository root. The extractor uses Python 3.12.13
in the repository environment. The readout records the model environment and
the hashes of both panels.

```sh
OPENBLAS_NUM_THREADS=1 .venv/bin/python .journal/2026-11-18-branch-replay/extract.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --offline --no-project --with scikit-learn==1.9.1 --with numpy==2.5.2 python .journal/2026-11-18-branch-replay/evaluate.py
```

[Input run manifest](../../.journal/2026-11-18-branch-replay/inputs.json) ·
[Per-run selections and paired metrics](../../.journal/2026-11-18-branch-replay/result.json) ·
[Source and output hashes](../../.journal/2026-11-18-branch-replay/SHA256SUMS)

A second extraction and fit reproduced both panel files and the result JSON
byte for byte. Reading the run receipts' best-location indices independently
reproduced the three primary winner counts.
