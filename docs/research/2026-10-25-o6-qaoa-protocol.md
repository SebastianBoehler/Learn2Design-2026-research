# O6 QAOA MaxCut parameter transfer testbed: predeclared protocol (October 25, 2026)

Written before any archive or test-campaign run. Runs so far, all excluded from reported numbers: simulator
checks against a dense SciPy reference (`lab/tests/test_o6_qaoa.py`), a learning-rate pilot on one n = 12 graph
(`lab/transfer/o6_qaoa/evidence/lr-pilot-n12.txt`), the landscape gate below, and CPU smoke runs of every arm at a
2,000-evaluation budget on a 4-graph archive (`lab/transfer/o6_qaoa/smoke/`, mechanics only). Context:
[transfer testbeds](2026-10-19-transfer-testbeds.md), [O4 protocol](2026-10-21-o4-esqueranto-protocol.md),
[zero-shot pilot](2026-10-23-zero-shot-protocol.md). Code: `lab/transfer/o6_qaoa/`. Confidential (embargo).

## Question

Donor transfer helped on F2, O4 and coarse-grid O2, and did not help on O3, where cold starts already succeed.
The working hypothesis is that donors help on multi-basin landscapes when neighbouring instances share
reusable structure. QAOA angles for MaxCut on random 3-regular graphs are a known case of both: local
optima are many, and optimal angles concentrate across graphs and sizes (Brandão et al. 2018; Zhou et al.,
PRX 10, 021067, 2020; Galda et al. 2021; Wurtz & Lykov 2021). Transfer itself is therefore not new here.
The question is whether **our pipeline** (archive → prior-ranked successive-halving audition → parallel Adam)
adds anything beyond the literature's warm starts, INTERP and fixed transferred angles, at equal budget.

## Family and simulator

- Instances: random connected simple 3-regular graphs (pairing model with rejection), spec `u3r:n=<n>:s=<seed>`.
  The archive uses seeds 0–47 with n cycling 12, 14, 16, 18. Test graphs use seeds from 100000, with n
  cycling 12, 14, 16, because an n = 18 test run would cost about 1 h per arm and seed at p = 10. There are
  only 85 cubic graphs on 12 vertices. A test graph whose cut-value histogram (an isomorphism invariant)
  equals an archive graph's is therefore redrawn at the same size from seed + 50000·attempt. Test indices
  12 and 19 were redrawn. No test graph is a relabelled archive graph.
- Objective: loss = 1 − ⟨C⟩/MaxCut, i.e. one minus the approximation ratio. C is the cut count, and MaxCut
  comes from brute force over all 2ⁿ cuts. Angles are x = (γ₁..γ_p, β₁..β_p), and the state is |+⟩ⁿ evolved
  by p layers of e^{−iγC} followed by e^{−iβΣX}.
- Exact statevector simulation in JAX, float64. Each layer applies the cost as a diagonal phase and the mixer
  as RX on blocks of 4 qubits. Gradients are adjoint (exact, O(2ⁿ) memory). The tests match the value against
  a dense `expm` reference to 1e-12 and the gradients against finite differences to 1e-8.
- Angles wrap to the period box, γ ∈ [−π, π) and β ∈ [−π/4, π/4). Cold starts are uniform on that box.
  The family's symmetries hold for every graph: β period π/2, time reversal, and γ_k + π with β_{j≥k}
  sign-flipped (odd degree). Donors are canonicalised on load (`qaoa.canonical`), which leaves their value
  on every graph unchanged and makes medians and layer shuffles compare like with like.

## Landscape gate (run before this protocol; archive-range graphs, never test graphs)

Each run used 24 cold Adam chains per graph and depth (lr 0.01, 2,000 steps). From the pilot, 1,000–2,000 steps
at lr 0.01 converge at p = 6 and are nearly converged at p = 10. p is the fraction of chains ending within the lock
tolerance of the best found. The rule was to proceed only at depths where cold starts rarely reach the best
basin (p ≤ ~0.3, as in O4). The per-depth table is reported either way.
Raw: `lab/transfer/o6_qaoa/evidence/landscape/gate-p{6,8,10}.json` (per-chain losses, histograms) and `.log`.

| depth p | graph | p (lock 2 % + 1e-4) | p at 0.5 % + 1e-5 / 10 % + 1e-4 | best ratio | median chain ratio | distinct end ratios |
|---|---|---|---|---|---|---|
| 6 | u3r:n=12:s=0 | 0.12 | 0.08 / 0.12 | 0.9585 | 0.9384 | 20/24 |
| 6 | u3r:n=14:s=1 | 0.12 | 0.04 / 0.12 | 0.9364 | 0.9129 | 20/24 |
| 6 | u3r:n=12:s=4 | 0.04 | 0.04 / 0.04 | 0.9839 | 0.9651 | 22/24 |
| 6 | u3r:n=14:s=5 | 0.04 | 0.04 / 0.12 | 0.9506 | 0.9258 | 22/24 |
| 8 | u3r:n=12:s=0 | 0.08 | 0.08 / 0.12 | 0.9755 | 0.9626 | 23/24 |
| 8 | u3r:n=14:s=1 | 0.08 | 0.08 / 0.08 | 0.9600 | 0.9445 | 22/24 |
| 8 | u3r:n=12:s=4 | 0.04 | 0.04 / 0.04 | 0.9889 | 0.9815 | 22/24 |
| 8 | u3r:n=14:s=5 | 0.04 | 0.04 / 0.08 | 0.9713 | 0.9510 | 24/24 |
| 10 | u3r:n=12:s=0 | 0.04 | 0.04 / 0.08 | 0.9867 | 0.9694 | 24/24 |
| 10 | u3r:n=14:s=1 | 0.04 | 0.04 / 0.04 | 0.9761 | 0.9595 | 24/24 |
| 10 | u3r:n=12:s=4 | 0.04 | 0.04 / 0.04 | 0.9910 | 0.9839 | 23/24 |
| 10 | u3r:n=14:s=5 | 0.04 | 0.04 / 0.04 | 0.9842 | 0.9708 | 23/24 |

p = 6: median p 0.08, 4/4 graphs with p <= 0.3.
p = 8: median p 0.06, 4/4 graphs with p <= 0.3.
p = 10: median p 0.04, 4/4 graphs with p <= 0.3.

The gate passes at all three depths, so the campaign runs p = 6, 8 and 10. With 24 chains, p = 0.04 means only the best chain itself reached the best ratio, so the true cold-start rate there is lower still. At p = 10 the gate's best may also be short of the global basin: in the pilot, lr 0.003 × 4,000 steps found 0.9928 on graph s = 0, against 0.9867 here. The campaign reference pools all arms, so it is tighter. Chain endpoints spread over 20–24 distinct ratios out of 24, so the landscape is multi-basin like O4 and F2, unlike O3 (cold lock 84 %).

## Lock and reference (fixed now)

The reference best L*(g, p) per test graph and depth is the minimum loss over (a) a cold reference of 32
chains × 2,000 steps on that graph (stage A, never an arm) and (b) every campaign run, all arms pooled.
A run **locks** if its best loss falls to ≤ 1.02·L* + 1e-4 within the budget. At L* = 0.05 that is an
approximation-ratio gap of 0.0011. The gate shows chain endpoints spread over 20–24 distinct ratio levels
out of 24, so the tolerance separates basins rather than convergence noise. Evaluations-to-lock are read from
the stored curve (a point at every ≥ 0.2 % relative fall) and censored at the budget. Lock rates are also
reported at tolerances (0.5 %, 1e-5) and (10 %, 1e-4) as a sensitivity check. The mean best ratio per arm is
reported as a continuous readout.

## Arms (equal evaluation budget)

One evaluation is one candidate's value or value+gradient at the target depth; prior scoring and the audition
count. An evaluation at a lower depth q (INTERP ladder only) costs q/p, its share of the simulation work.

| Arm | Start | Selection / refinement |
|---|---|---|
| cold | 4 uniform random starts | none; budget split evenly |
| restarts | 48 uniform random starts | score all, top 16 → successive halving (100, 200 steps) → refine top 4 |
| library | every archive design at this depth (48; other graphs, n 12–18) + N(0, 0.02) jitter | same pipeline |
| shuffled | the same donors, γ permuted among layers and β among layers | same pipeline |
| interp | INTERP: 4 random depth-1 starts, 300 Adam steps per depth, interpolate q → q + 1 up to p | 4 chains refined with the rest |
| median | element-wise median of the canonical archive angles (fixed-angle transfer) + jitter | 4 copies refined with the whole budget |

All arms use Adam with lr 0.01, and the restarts arm's pool size (48) matches the archive size. The factory
stores every archive design with no quality filter: each graph is solved by the restarts pipeline at 32,000
evaluations, with optimizer seed 7,000,000 + 100·index + p. The median arm also records the **unrefined**
fixed-angle ratio, the literature's zero-optimisation baseline. INTERP is close to deterministic, because the
depth-1 landscape funnels every start to one point (smoke runs: identical across seeds). Its seed variance is
therefore near zero by construction, and its contrasts are read per graph.

Budget: **B = 16,000 evaluations per run** (4,000 steps per cold chain, at least 2× the gate's convergence horizon).
Grid: **24 test graphs (8 each at n = 12, 14, 16) × 6 arms × 5 optimizer seeds (0–4) × depths 6, 8, 10**,
2,160 runs, paired by (graph, seed) within a depth. Each depth is read separately.

## Readouts (predeclared; effect sizes, no pass/fail rule)

Per arm and depth, pooled over the 120 (graph, seed) pairs: lock rate, RMST of censored evaluations-to-lock,
median evaluations-to-lock, mean best ratio, and lock rate per test size n. For median: the unrefined
fixed-angle ratio. For interp: the ratio at the start of the target depth.

Contrasts per depth: library − cold, library − restarts, library − shuffled, **library − interp**,
**library − median**, shuffled − cold, restarts − cold, interp − cold, median − cold. Each reports the
per-graph mean difference in lock rate, RMST and best ratio with 95 % bootstrap CIs over graphs (10,000
resamples), plus a paired sign test on censored evaluations-to-lock (ties dropped). `summarise.py` computes
all of them.

Reading guide, stated now. Transfer by our pipeline is supported to the extent that library beats cold
**and** restarts **and** shuffled. Whether it adds anything beyond the literature is the library − interp and
library − median contrasts, in both lock rate and evaluations-to-lock. If library ≈ median, then concentration of
optimal angles carries the gain, and the archive plus audition add nothing beyond one transferred angle vector.
If library > median, then the diversity of donors (several basins on offer, audition picks one) matters. If
shuffled ≈ library, the schedule shape carries no information beyond the value statistics. The per-size
breakdown shows whether gains depend on archive graphs of the same n.

Expectations stated now, from the literature and the smoke runs: library, median and interp all beat cold
clearly. Library vs median and library vs interp are the open contrasts. Fixed angles are known to be near
optimal for 3-regular graphs at low p, so a small or null library − median difference is a plausible outcome
and would be reported as such.

## Not in scope

n = 18 test graphs, other graph families (Erdős–Rényi, weighted), cross-depth donors (p − 1 donors via INTERP
into the library), archive-size curves, and shot noise or hardware noise. These are follow-ups only if the
primary reading is informative.

## Compute

CPU-only JAX, prepared for Galvani v100/2080 partitions with an idle GPU (as F2/O2), 4 CPUs, 16 GB, 8 h limit.
Command lines and estimates are in `lab/transfer/o6_qaoa/jobs.txt` (208 jobs, about 720 job-hours with a 2×
margin over a laptop measurement; stages A archive + references → B merge → C test runs). **Not submitted**:
the user decides.
