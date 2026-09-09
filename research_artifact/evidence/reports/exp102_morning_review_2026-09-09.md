# September 9 morning review: all scheduled overnight work complete

Access restored following the user's SSH refresh. Both EXP102 native baselines
completed successfully:383 job2860595 at08:42:39 CEST and384 job2860597 at08:43:50.
Their complete raw results passed their own archived validators, finite feasible
minimum, clocks/counts, source-fork and actual screen-byte checks.

| Topology | Native four-hour loss | Geometry four-hour loss | Relative reduction |
|---|---:|---:|---:|
| 377 | 0.16893837690835017 | 0.16394444169521927 | 2.9561% |
| 379 | 0.4275909632949278 | 0.41416791522492497 | 3.1392% |
| 383 | 0.42673632907112635 | 0.39725263423838003 | 6.9091% |
| 384 | 0.41049017286342965 | Unrun | Unpaired reference |

The377/379 same-allocation pairs supply two directional wins but fail EXP101's
frozen mean-delta<=-0.02 requirement: observed mean delta-0.009208491641566868.
Fresh383 has delta-0.02948369483274632. It cannot replace that failed gate, and
its runtime caveat prevents treating it as fully matched causal replication.
Do not pool the three comparisons to redefine an advancement gate after seeing
their results. No candidate promotion or automatic geometry384 follows.

## Fresh383 compatibility and limits

Source, topology/base, optimizer/proposal seeds, evaluator sources/fingerprint,
JAX accelerator settings and environment match. All1024 initial candidate arrays
match exactly; selected starts differ. Merits and feasibility match exactly.
Three screen-loss entries differ by at most1.7763568394002505e-15.

NumPy2.4.6 version and metadata match, but its normalized installation RECORD
hash differs: native75cff0de726745bf585716555c60038207cbff075692a093dc4da8e2cea06b05
versus geometryce55e1c8dd12383b2d799987fbd05aac9680fa50b877e6af70af7bf12ab5d1fb.
All other explicitly collected package identities match. The normalizer includes
installed entry-point records; a path-dependent difference is possible, but the
retained fingerprints alone do not establish its cause. Do not dismiss the
difference or claim exact package equivalence. The runs occurred on separate
allocations at different times; matching initial pools is not trajectory equality.
Individual endpoint validity and cross-run causal comparability are distinct.

## What this adds to our thinking

The coordinate choice changes which promising starting points receive refinement.
The observed gains support keeping this mechanism insight, while the failed
effect-size gate and fresh-run caveat limit advancement. Earlier intermediate
gains narrowed at four hours, reinforcing the need to score the actual horizon.

The public portfolio is an attainable reference with attributed proposal and
refinement principles. Its large improvement over submission48 remains the public
method's gain. Our geometry investigation contributes a specific question and
measured intervention; it has not yet established the improvement required for a
submission candidate. Small implementation size is not a disqualification.

Prior selection repeats and fixed-learning-rate experiments remain closed under
their negative gates. Stable scaling helped the surrogate prediction task, but
the physical encoding did not pass its improvement gates or demonstrate optimizer
benefit. These findings should constrain our design, not be stacked as assumed
additive gains. A policy deciding continuation versus restart still requires
matched alternative-action data and complete search states before training.

## Closure, schedule and decision

Both smoke/science controllers and detached observers succeeded.38files per
EXP102 deployment were retained. Fresh exact accounting, owned-user queue
exclusion, file/archive hashes and ownership preceded removal of both successful
remote roots. Science elapsed14853+14834seconds, smoke0 each; actual allocation
usage was8.246389GPUh. All five night science allocations together used28.787778
GPUh including setup. No active campaign reservation remains after terminal debit.

No GPU experiment is running or queued in this authorized night campaign.
Geometry384 and EXP103 remain unrun. The former13:15 estimate is not scheduled.
The morning review closes this overnight schedule; it does not approve a new
candidate, confirmation run or upload.40scienceGPUh confirmation remains reserved
and five metadata-only groups remain excluded from development.

Candidate freeze today15:00 and review-ready delivery Thursday20:00 remain targets,
not achieved readiness. A new full4h+4h development pair started around09:00 cannot
finish by15:00; final five-pair confirmation on two lanes takes24science wallhours
plus setup and queue. Any new contribution study requires an explicit revised
critical path and frozen hypothesis. Do not spend confirmation on an unestablished
candidate merely to fill idle GPUs. Submission48 remains unchanged.

Retained evidence: `run_data/round2/completed-arms-20260909-0855.json`,
`run_data/round2/exp102-terminal-20260909-0855.json`,
`run_data/round2/fresh383-paired-terminal-20260909-0855.json`, and the EXP101 report.
Exact per-deployment closure pointers are `terminal-validation-20260909-0855.json`
and `cleanup-20260909-0900.json`. Capture labels are identifiers; UTC timestamps
inside the records establish actual observation and cleanup time.
