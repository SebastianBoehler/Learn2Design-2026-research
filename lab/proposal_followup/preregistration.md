# PROPOSAL-FOLLOWUP-001 — fresh fixed proposals and differential evolution

Authorized September 21, 2026: up to **40 additional allocated GPU-hours**,
four initial lanes, then at most two; aim to finish by September 22, 09:00
Asia/Shanghai (01:00 UTC, 03:00 CEST). No automatic replacements or expansion.
Submission 213 and all predecessor source/results remain unchanged.

## Evidence and questions

CMA-POPULATION-001R completed six four-hour development arms on 415/416.
Fixed Gaussian proposals U beat native N on both, mean U-minus-N -0.0363195995.
CMA C lost to N (+0.0398539901 mean) and U (+0.0761735896); its gate rejected.
Two reused development cases do not establish generalization or a ranking.
Predecessor full raw verification must complete before dispatch.

Question 1: does the exact U policy improve new-topology four-hour endpoints?
Question 2: can selection among evolving candidate designs improve basin discovery?
D is DE/rand/1/bin plus the same native Adam refinement, a different population
proposal algorithm. It is not an Adam replacement or an unconstrained redesign.
The reason to test D is a hypothesis: candidate-wise selection may use the short
proposal allowance better than fitting covariance matrices. This is not established
by the failed CMA result. Reference algorithm equations:
https://docs.scipy.org/doc/scipy-1.15.3/reference/generated/scipy.optimize.differential_evolution.html

## Frozen arms

| Index / lane | Case | Method | Optimizer / proposal seed | Scored seconds |
|---|---:|---|---|---:|
| 0 / 0 | 419 | N native | 200101 / 201101 | 14400 |
| 1 / 1 | 419 | U fixed proposals | 200101 / 201101 | 14400 |
| 2 / 2 | 420 | N native | 200102 / 201102 | 14400 |
| 3 / 3 | 420 | D differential evolution | 200102 / 201102 | 14400 |
| 4 / 4, first | 421 | U | 200103 / 201103 | 14400 |
| 5 / 4, second | 421 | N | 200103 / 201103 | 14400 |
| 6 / 5, first | 422 | D | 200104 / 201104 | 14400 |
| 7 / 5, second | 422 | N | 200104 / 201104 | 14400 |

Cases are reserved prospectively by local historical audit plus zero-evaluation
remote base/topology/corpus checks. No resampling after a collision. Paired cases
must share exact base and initial screen hashes. A separate supplied-method S
comparison is not in this finite budget; no submission-facing promotion follows.
U and D run on different cases: do not treat their cross-case means as a paired
U-versus-D comparison. Keep initial and subsequent evidence distinct.

## Algorithms and exposure

N and U call the unchanged CMA-POPULATION-001R reference factory. Native complete
recipe: donor screen 1024, diverse shortlist 64, 16 chains, Adam with its existing
learning-rate schedule and native restart/selection logic. No extra polish.
U uses four fixed Gaussian centers, sigma 0.4, 64 generations of 32 per island.
D uses the identical four center rule and initial Gaussian generation; each island
then evolves 32 actual designs for 63 deferred generations. For each target choose
three distinct donors excluding that target, mutant a + 0.5*(b-c), crossover 0.9
with one mandatory coordinate; accept on native-merit <= previous merit. Donors
are sampled within an island. Independent RandomState(proposal_seed + island).
All coordinates are the native unbounded optimization coordinates; no clipping,
restart, covariance fitting, extra objective or uncharged setup evaluations.
Each method retains all 8192 actual proposals, fitness, feasibility and fingerprints;
D additionally retains donors, crossover masks, accepted flags and surviving states.
Both rank all initial/proposed candidates by native merit, stable top 1024, then
run unchanged native diverse selection and Adam. Proposal time is charged to the
four-hour scored clock; more than 24 minutes or incomplete work fails the arm.
Warmup recovery is classified by actual scoring and native phase evidence.

## Continuation, failures and decision

Gate waits for all four initial science jobs. Any failed/incomplete arm, mismatched
identity/base/pool, invalid arrays or phase failure denies follow-up scoring.
Otherwise each family separately earns its one fresh pair if candidate-minus-N
<= +0.02. This is a replication admission bound, not a claim of improvement.
A family exceeding +0.02 is stopped; its unused lane is not reassigned.
A complete fresh pair with delta <= -0.01 motivates a later preregistered larger
panel and supplied-method comparison. Report ties, harm and mixed effects without
promotion; two cases per family are insufficient for rank or significance claims.

Four initial science allocations cap at 04:35 each; two follow-up allocations at
08:35 each; six infrastructure probes and one gate cap at 00:05 each. Hard sum
**36 hours 5 minutes**, scored maximum 32 hours, no retries. Exact Galvani,
gfh527 / gehler, a100-galvani / normal, one A100 per allocation; science 4 CPUs,
32 GiB; infrastructure/gate 2 CPUs, 8 GiB. Held-submit controller is mandatory.
Observer accounting timeout is 24 hours, separate from GPU time limits, because
dependent smoke jobs may wait behind the initial four-hour wave.
All science/gate scripts have scheduler deadline 03:00 CEST September 22.
Coordinator needs remaining full scored budgets plus 30 minutes before starting;
late pairs skip in full, never shorten their clocks. Follow-up lanes depend on
the terminal gate and cannot overlap the initial science wave. No remote deletion.

## Retention and validation

Retain immutable source/spec/script identities, runtime and zero-evaluation entry,
full curves and cutoff losses, all candidate and DE arrays, selected starts, phase
records, gate, stdout/stderr/controllers and exact Slurm accounting. Reconstruct
DE proposals/selection from seed and fitness; verify complete handoff pool and
endpoint from raw histories. Reuse the current runtime and exact packaged reference.
Test the actual native three-output screen contract locally, unchanged N/U
factory identity, DE dynamics and scheduler graph before freezing/uploading.
Account actual GPU seconds once under the shared usage lock; preserve other entries.
Quiet monitoring continues overnight; notify meaningful results, skips or failures.
