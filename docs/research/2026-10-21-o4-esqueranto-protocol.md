# O4 esQueranto heralded-state transfer testbed: predeclared protocol (October 21, 2026)

Written before any archive or test-campaign run. Runs so far, all excluded from reported numbers: an
esQueranto/reference parity check, a cutoff-16 landscape probe (6 instances per kind), the cutoff-24 landscape
diagnostic on archive-range instances (the go/no-go gate below), a donor head-start check on archive
instances and their neighbours, and CPU smoke runs of every arm at tiny budgets. Context:
[transfer testbeds](2026-10-19-transfer-testbeds.md); closest relatives
[O3 protocol](2026-10-20-o3-pytheus-protocol.md) (negative, cold lock 84 %) and
[F2 result](2026-10-21-f2-market-result.md) (positive, cold lock 2 %). Code: `lab/transfer/o4_esqueranto/`.

## Question

Does the pipeline (archive of solved instances → donor transfer → prior-ranked successive-halving audition →
parallel Adam) transfer to heralded non-Gaussian state preparation in esQueranto (Krenn lab, MIT,
arXiv 2610.00750), a continuous-variable quantum-optics family whose landscape the diagnostic shows to be
multi-basin? Working hypothesis under test: transfer gain tracks how rarely cold start finds the good basin.

## Family and simulator

- esQueranto 0.1.0 (JAX 0.7.2, float64), separate env `.venv-o4`. Fixed template, 3 optical modes:
  coherent injection `laser(m, amp, aph)` and squeezing `sms(m, r, sph)` on every mode, a rectangular
  3-splitter mesh `bs(t_k, p_k)`, an output phase, ideal PNR heralding on modes 1–2 with pattern n.
  19 real parameters with fixed keys: donors transplant by key (identity map). Bounds: amp ≤ 1.5, r ≤ 1.0
  (8.7 dB), t ∈ [0, π/2] (clipped); phases wrapped.
- Photon cutoff 24 (global truncation, 2,925 amplitudes). Loss = 1 − F + 0.01·max(0, log10(1e-4/P))² +
  10·max(0, leak − 1e-3), F = heralded-state fidelity to the target, P = herald probability, leak = norm lost
  to the cutoff before detection. Reason for the leak term: in the cutoff-16 probe, two GKP designs reached
  F = 0.95–0.96 that collapsed to 0.49–0.75 at cutoff 24 and in the independent reference (truncation exploit).
- **Instances** = (target, herald pattern), family "mix" cycling three kinds by index:
  even/odd cat |α⟩ ± |−α⟩, α ∈ U(1, 2), patterns (2,2) / (2,1); finite-energy GKP |0_L⟩, envelope δ ∈ U(0.35, 0.6),
  pattern (3,3); ON state |0⟩ + a|k⟩, k ∈ {2, 3, 4}, a ∈ U(0.5, 1.5). Targets are Fock-truncated to the
  heralded space. Archive specs use seeds from 0, test specs from 100000; a test spec equal to an archive spec
  (one 3-decimal coincidence, test index 1) is redrawn with the same kind from seed + 50000, so no test spec
  equals an archive spec (checked by `make_jobs` and a test). Neighbouring instances exist in the archive (same kind, nearby parameter) as well
  as far ones (other kinds, other patterns).

## Landscape gate (run before this protocol)

Cold chains to convergence (40 per instance, 3,000 Adam steps, lr 0.03) on archive-range instances; p = fraction
of single chains ending within the lock tolerance of the best found. Result and raw:
`lab/transfer/o4_esqueranto/evidence/landscape/`. Gate: proceed only if p ≤ 0.3 on most instances. It passed:
p per instance cat 0.17, 0.23, 0.05, 0.15; GKP 0.12, 0.07, 0.03, 0.05; ON 0.12, 0.23, 0.10, 0.05 (12/12 ≤ 0.3; the
cutoff-16 probe gave 18/18). This family is multi-basin at this size, unlike O3.

Head start before this protocol (9 archive instances, neighbour = same kind with α/a + 0.05 or δ + 0.02, 16 chains ×
1,000 steps, lock to the neighbour's best basin): transplant 0.89, cross-kind donor 0.46, shuffled 0.35, random 0.10.
Expectation stated now: library > cold is likely; the informative contrasts are library vs shuffled and vs restarts,
and the per-kind breakdown, since shuffled and cross-kind donors already beat random starts.

## Lock and reference (fixed now)

Reference best L*(i) per test instance = minimum penalised loss over (a) a cold reference of 40 chains ×
3,000 steps on that instance (stage A job, never an arm) and (b) every faithful campaign design, all arms
pooled. **Lock** = best loss ≤ 1.1·L* + 1e-4 within the budget with a faithful best design (fidelity gate
below). Evaluations-to-lock are read from the stored curve (a point at every ≥ 1 % relative improvement),
censored at the budget. Secondary: fixed-threshold lock F ≥ 0.99 (faithful), best F and P at the budget.

## Arms (equal evaluation budget)

One evaluation = one candidate's loss (value or value+gradient). Prior scoring and audition count.

| Arm | Start pool | Selection |
|---|---|---|
| cold | 4 random starts in the box | none, budget split evenly |
| restarts | 48 random starts | score all, top 16 → successive halving (100, 200 steps) → refine top 4 |
| library | every faithful archive donor with loss ≤ 0.05 (≈ 48) | same pipeline |
| shuffled | the same donors, values permuted among same-type keys (amp, aph, r, sph, t, p) | same pipeline |

Every pool candidate receives N(0, 0.02) jitter, then projection. Donors with the test spec are excluded.

Budget: **B = 24,000 evaluations per run** (6,000 steps per cold chain, twice the diagnostic's convergence
horizon). Grid: **24 test instances (8 per kind) × 4 arms × 5 optimizer seeds (0–4) = 480 runs**, paired by
(instance, seed). Archive: 48 instances, one `restarts` run each at 48,000 evaluations, optimizer seed
7,000,000 + index, all stored including misses; the library takes those with loss ≤ 0.05 that pass the gate.

## Metrics and decision rule (predeclared; same structure as O3 and F2)

Per arm, pooled over the 120 (instance, seed) pairs: lock rate; RMST of censored evaluations-to-lock; per-kind
lock rates. Contrasts per instance with 95 % bootstrap CIs over instances, and paired sign tests on censored
evaluations (ties dropped). `summarise.py` applies the rule. Transfer is **supported** only if all hold:

1. library lock rate exceeds cold by ≥ 0.15 with the instance-bootstrap CI excluding 0, or library median
   evaluations-to-lock ≤ 0.5 × cold's with lock rate not lower;
2. paired sign test library vs cold p < 0.05 in the library's favour;
3. shuffled shows no comparable gain (lock gain ≤ half the library's) and library beats shuffled (sign test
   p < 0.05);
4. library beats restarts (lock CI excluding 0, or sign test p < 0.05).

If (1)–(2) hold but (3) fails: "donor value statistics help", not transfer. If (4) fails: "audition/multi-start
helps". Cold lock ≥ 0.9: single-basin, cannot show transfer. No arm locking on most runs: budget too small.

Risk stated in advance: neighbours of the same kind in the archive make part of any gain interpolation
between nearby targets (the GW-band analogue). The per-kind breakdown and the head-start check's cross-kind
arm show how much survives without a near neighbour; a claim beyond "transfer from neighbouring instances"
needs a follow-up with neighbours removed (archive-distance ablation, not in this campaign).

## Fidelity gate for designs (every stored design)

`inspect_design.py`: F and P at cutoff 24; the same at cutoff 32 (same target, zero-padded); F and P from an
independent dense NumPy/SciPy simulation (`reference.py`: per-mode cutoff 30, squeezing by `expm`, beam
splitters by exact creation-operator expansion; no esQueranto code); F at detector efficiency 0.95; mean and
minimum F under 1 % multiplicative parameter noise; keys saturated at a bound. **Faithful** = |F₂₄ − F_ref|
≤ 1e-3 and |F₂₄ − F₃₂| ≤ 1e-3. Unfaithful designs are never donors and never count as locks; if the faithful
fraction differs between arms by > 0.2, the comparison is re-read on faithful runs only and reported both ways.
Parity before this protocol: on low-photon random circuits esQueranto and the reference agree to < 1e-6
(`lab/tests/test_o4_esqueranto.py`); on optimised designs they agree to ≤ 1e-3 when the cutoff has converged.

## Not in scope

Archive-size curve, neighbour-removed archive, more modes (M = 4), detector loss in the objective, structured
(Laguerre–Gaussian) modes. Follow-ups only if the primary reading is informative.

## Compute

CPU-only, 4 cores and 8 GB per job, every job ≤ 4 h with a 2× margin over a laptop measurement taken under
heavy contention (70–110 evaluations/s per process). 69 jobs: stage A = 8 archive shards of 6 instances and
12 reference shards of 2 test instances; B = merge; C = 48 shards (each test instance split into seeds 0–2
and 3–4). Command lines and the estimate: `lab/transfer/o4_esqueranto/jobs.txt`.
