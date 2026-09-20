# Candidate C: donor-correlated initial screen

**Specification only; not implemented or evaluated.** This is a new local
hypothesis inspired by distribution/linkage methods, not a reproduction or SOTA
claim. See [literature](2026-09-19-literature-review.md) and
[campaign](2026-09-19-48h-proposal.md). No extra target evaluations are proposed.

## Actual operating envelope checked locally

- Frozen released-case metadata in
  `run_data/exp118/prepared-repo/lab/public_panel/bases.json` gives183–196
  parameters,50 frequencies and size3 for public1–10. These are existing bases,
  not newly generated or certified-fresh instances.
- Installed `dfbench/problems/uifo/uifo_problem.py` exposes exact differentiable
  loss and auxiliary powers, scalar sensitivity loss, penalty and feasibility.
  It computes spectra internally but does not return a public spectral-vector
  callable. Auxiliary Jacobians would require extra charged differentiation.
- Parameter roles include reflectivity, tuning, dB, angle, power, mass and length;
  tied parameter groups and physical power constraints matter. A fixed topology
  is optimized; redesigning the graph is not an allowed extra search dimension.
- `docs/submission.md` and `docs/scoring.md` specify one H100SXM5/80GB,
 16vCPU/128GiB,40GiB storage, four scored hours within a4h30container envelope.
  Proposed A100 experiments are not H100 qualification. No direct simulator
  imports or target objective calls before `start_logging()` are permitted.
- CPU HDF5 inspection of `run_data/exp092/reference/dataset.h5` found29,650
  records,12,437 distinct topology strings,28,863 size3 and787 size4 records;
  sensitivity arrays have50 frequencies. These selected endpoints are not an
  unbiased trajectory dataset or proof of unseen-topology generalization.

## Exact inherited native behavior

Attribution target: `run_data/exp092/reference/rank4_compatible.py`, SHA256
`54feb6fd8c3227ac9cd36fa03493ba147f219163fb17cfeea929e29670c942f3`.
This is the attributed public-compatible source, not authenticated equivalence
to another competitor's uploaded ZIP. Asset identities are recorded in
`lab/public_reference/assets.json`.

The baked recipe uses16 chains; `_build_starts` constructs96 transplants but
returns16. `_screen_once` preserves those16 and adds336 jitters at each logit
sigma0.15,0.4,0.9, for1024 candidates. It selects16 from the best64 with the
existing range-weighted logit distance. Keep that distance unchanged: replacing
it with unweighted logits was already tested unsuccessfully.

Native also implements optional `screen_fp="pure"/"hybrid"` auxiliary-power
selection and `init_niche="spec5"` corpus-spectrum niches. They are not newly
invented options; spectrum niches use corpus labels, not a target spectrum API.
The fixed-refinement R path currently returns `fps=None`. Do not assume R already
supports a post-refinement physical-response selector for free.

## One-change intervention

Let Z be the exact16-by-d logit matrix entering native screening. No donor
reranking, extra transplants, phase repair or public-corpus retraining.

1. Center each column of Z. Compute sample standard deviation with denominator15.
   For standard deviation greater than1e−12, divide the centered column by it;
   set nonvarying standardized columns to zero. Call this matrix A.
2. Define `Rho = A.T @ A / 15 + diag(nonvarying_columns)`.
   Define `K = 0.5 * I + 0.5 * Rho`. The fixed shrinkage is not tuned on outcomes.
   K is positive definite, has unit diagonal and minimum eigenvalue at least0.5
   in exact arithmetic; the nonvarying-column rule is part of the model, not an
   error-recovery fallback. Nonfinite inputs or failed factorization stop the arm.
3. Compute a lower Cholesky factor L with `K = L @ L.T` once, after logging starts.
   At each native sigma, draw exactly the same parent indices and standard-normal
   array E, in the same RNG order/shapes as native. Use `E @ L.T` instead of E.
4. Preserve the16 original candidates, pool size1024, score/aux evaluation width,
   all64-to16 selection logic, feasibility merit, native moments/clocks, LR,
   schedule, archive and subsequent donor kicks. Only the first screen changes.

Every coordinate retains unit noise variance and expected squared norm d.
Realized marginal samples and radial distributions need not match native N;
do not claim exact finite-sample marginal preservation. K can be anisotropic
despite its unit diagonal. This is neither full CMA adaptation nor refinement.

### Orientation control Q

Use the same transformed noise as C, then multiply coordinates by fixed signs:
zero-based even columns−1, odd columns+1. Q has covariance D K D, where D is
diagonal with those signs. It preserves eigenvalues, diagonal variances and,
for each realized draw, its norm and absolute coordinate amplitudes. It reverses
cross-sign correlations without changing donor centers or normal RNG consumption.

This is an orientation diagnostic, not a perfect destruction of donor structure:
same-sign correlations survive and the native coordinate ordering is structured.
C beating Q at30min would support only this diagnostic. Without a full-budget Q
control, even a later C win cannot prove all benefit comes from physically useful
covariance rather than a generic changed proposal distribution. Never promote Q
because it happens to win, or try another sign pattern within this campaign.

## CPU-only feasibility evidence from an existing artifact

No simulator or JAX evaluation was called. Read the existing screen at:
`run_data/exp101/exp092-geometry377-20260908-202127-8f417da8/`
`capture-20260909-0451/science/raw/rank4-result.screen-1.npz`.

- Current NPZ SHA256:
  `0a738403127751a8baadf489455e65cb02ca5c0e38d8515ef8918ed2f57bb7eb`.
- Adjacent raw JSON current SHA256:
  `8ffc6dfe852321d2ca7928fc70413ddc86ecf1a3656fed8fbf537a0cd686f404`.
- File hash and all five contiguous-array hashes matched that raw JSON's screen
  metadata: candidates, merits, losses, feasible flags and fingerprints.
  This validates one retained screen against its adjacent metadata, not the
  entire historical campaign or independently authenticated remote bytes.
- Candidates shape1024×187; fingerprints1024×302. The first16 donors have187
  varying columns. K minimum/maximum eigenvalues were approximately0.5/20.8243;
  trace187; participation ratio `(trace K)^2 / trace(K^2)` approximately32.69.
- One local CPU construction/factorization/1008-noise-draw/control calculation
  took0.0868seconds. C/Q per-row norm and absolute-coordinate discrepancies were
  exactly zero in this check; covariance orientation Frobenius change42.0831.
  Seed0 here is an arithmetic diagnostic, not a proposed optimizer seed.

This establishes nontrivial, finite algebra and a cheap local implementation
path. It does **not** establish useful physics, target feasibility, GPU runtime,
screen quality or endpoint improvement. The old raw log also contains a screen
warmup OOM/reduced path; its historical throughput is not a clean calibration.

## Falsification, admission and limitations

Before any approved GPU allocation, add narrow CPU tests under `lab/tests/` for
PSD/diagonal rules, constant columns, nonfinite rejection, unchanged RNG state and
parent indices, untouched16 donors, exactly1024 proposals, C/Q norm invariants,
first-screen-only patch scope and unchanged native source hash. Test controller
gates, deadlines, atomic persistence and no-evaluation preflight separately.
Use existing future-only `lab/` components, never rewrite `.weco/` campaigns.

Then check the two public diagnostic screens in-clock. Record K/donor/noise/parent
hashes, selected candidate IDs, feasible fraction, descriptor diagnostics and
phase wall times. Identical N/N runs calibrate baseline variability and common-work
versus wall-time differences. Equal screen counts alone do not equal equal cost.

Between-donor covariance is a noisy rank≤15 estimate before shrinkage; it may
describe incompatible basins or transplant artifacts, especially across angular
coordinates. A diagonal unit variance does not make the proposal physically
neutral. Do not add role blocks, shrinkage sweeps or angular recoding after seeing
results. A failure rejects this configuration, not all structured distributions.
The [full schedule](2026-09-19-48h-proposal.md) specifies the actual decision gates.
