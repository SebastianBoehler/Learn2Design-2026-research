# Handoff: from capture to depth (October 12, 2026, evening Berlin)

Supersedes the [October 11 handoff](2026-10-11-handoff-fable.md) for current state; that file
keeps the challenge contracts and tooling details. Raw evidence and every number below live in
`.journal/day-review-20261011/` (gitignored, keep this checkout): `fable-log.md` (chronological
receipts), `review-fable/` (physics, statistics, optimization reviews, ablations, noise
decomposition), `gapdecomp/`, `lockacct/`, `tools/` (pull/readout scripts), `handoff-research/`
(literature). Deadline: **October 15, 23:59 AoE = October 16, ≈13:59 Berlin**; only the last
upload counts; uploads need the human's explicit action.

## 0. Read this first (state at writing)

| Item | State |
|---|---|
| Uploaded | **C as Codabench submission 509** (Oct 12 14:19, 67f27c9d…; `submissions/current/manifest.json`; 449 in history). Re-upload only if C2 or H is better. |
| Ready to upload | `run_data/submission-C2-20261012/learn2design-submission-C2.zip` (f3cb5505…, preferred over the uploaded C) ; C zip at `run_data/submission-C-20261012/`. Both byte-identical to the packages their 4 h runs executed; upstream validator VALID, 0 warnings; organizer Round 3 requests (regular module, public metadata API, no second problem) met. |
| Leading evidence | C − MAL5-new −0.157 (stage 1, 25 pairs) and −0.106 (stage 2, 25 pairs, p≈0.015–0.022). C2 − C −0.044 (30 pairs, mean favours C2). C ≈ v2 − 0.03…−0.06. |
| In flight | H = C2 + per-chain step ×0.2 after lock: stage 1 (24 runs, ends ≈23:30 Oct 12) and stage 2 (25 runs, ends ≈00:30 Oct 13). Readout scripts: `tools/paired.py`. |
| Cluster | Galvani normal QOS cap 36 jobs; contention swings (234 → 16 pending today, Ferranti outage). Excluded bad nodes: cn207 (GPU fault), cn213, cn232 (Lustre missing). SSH MFA master expires ≈hourly. |

## 1. The problem from first principles

- **What is scored.** Mean over 50 log-spaced points (20 Hz–5 kHz; 40% below 200 Hz) of
  log10(S/S_Voyager) for the best feasible logged design in 14,400 s, averaged over 10 hidden
  random 3×3 topologies. A flat 4× amplitude gain over Voyager is −0.60.
- **What limits sensitivity.** Only quantum noise matters in practice (≥85% of noise power in every
  band of every design we decomposed; laser amplitude/frequency noise is negligible; no thermal
  noise is modelled, so 0.1 m cavities with 0.01 kg mirrors are legal). Shot noise falls with
  stored optical power; per-element power is capped (3.5 MW hard side, 2 kW soft side), so the
  levers are *how many capped cavities the signal passes through*, *bandwidth shaping*, and
  *back-action management* (radiation pressure on light mirrors). Injected squeezing is in the model but
  decoupled from the readout in every design class we found (20 dB changes the loss by <1e-6);
  the deep designs instead generate ≈17 dB of *internal ponderomotive* squeezing (§4).
- **What a deep design is (measured).** A *series-arm circulator interferometer*: one carrier passes
  two (best case three) 4 km arms at 3.49 MW in series through a directional-beamsplitter cell; a
  second circulator cell is the signal-extraction cavity; a resonant 0.01 kg two-mirror cavity at
  ≈0.6 MW acts as a ponderomotive squeezer (worth ≈0.16); ≈20 mirrors are critical as walls,
  corridors or couplers. Hand-pruning to the "hot ring" destroys it (+3…+22): it is a grid-wide
  coupled network, so it must be *found or transferred*, not constructed by hand.
- **What the optimizer sees.** ~190 bounded coordinates in sigmoid space; a broad plateau near
  +0.4; rare "locks" where a chain reconfigures discretely (mirrors 0↔1, km length moves, masses to
  bounds) and drops 0.25–0.4 in 10–20 min; inside a basin, resonances make curvature extremely
  anisotropic (phase tolerances 1e-3…1e-9 relative).
- **Hardware.** The official H100 makes only ≈10% more evaluations per 4 h than our A100s
  (official Round 3 counts), so A100 results transfer directly.

## 2. How the method and the understanding evolved

| Period | Method | Official / measured | Understanding at the time |
|---|---|---|---|
| Sept | S (213) → N (366/449): public-dataset donor transplants + parallel Adam | R2 +0.179 rank 10; R3 +0.179 rank 17 | Tuning around an incumbent; ±0.02–0.1 effects chased on 2–4 cases |
| Oct 6–7 | Strategic review | gap 0.4–0.7 opens in the first 15 min | Wrong reference point; designs are local optima at the power limit; coordinates freeze donors |
| Oct 8–10 | MA/MAL: audition + library of *our own* deep endpoints | MAL4/MAL5 −0.27 vs 449; R3 two-seed −0.170 | Start source matters; ~25 other changes never moved the mean |
| Oct 11 | SPRINGFIRST v2 (constructed + library-routed starts); 8 h asymptote; physics/stat reviews | v2 two-seed R3 −0.248; 8 h: MAL5 −0.234, v2 −0.367 | Deep class = series-arm circulator network; gap = basin *discovery*, not budget |
| Oct 11–12 | **C: library-majority admission** (14 library slots instead of ≈2) | C − MAL5 −0.157 / −0.106 (two stages); R3 −0.282 (≈rank 3) | Locks come from library transplants (35/59 vs 3/218 corpus); capture fixed |
| Oct 12 | C2 (library 166→203); fork3 (post-lock refiners); **H** | C2 − C −0.044; fork3 LR×0.2 beats scheduled LR 7/7 | Remaining gap is uniform *depth inside 4 h*; scheduled LR overshoots the basin floor |

### What actually moved the score (all fresh-panel, paired)
1. Public donor recipe (Sept): −1.08 vs random starts.
2. Own deep-endpoint library (MAL, Oct 8): ≈ −0.12…−0.20.
3. Library-*majority* admission (C, Oct 11–12): −0.13 pooled over 50 pairs (two seeds, fresh cohort).
4. (pending) Post-lock step-size cut (H).

### What did not (each tested on matched contexts; all |Δ| < 0.05)
Curvature/Newton polish (in float32 — see §4), restarts, rotations alone, audition breadth (MAL5
extension), audition cap (A), later selection + per-chain trust region (B), penalty continuation
from plateau states (fork2), re-lock/finetune/cooldown forks, motif injection, constructed
skeletons without transfer (SPRINGFIRST v1), squeezing on finished designs, low-frequency loss
reweighting, single-mirror readout surgery, arm-count re-ranking (depth does not track the number
of 3.5 MW arms across 75 designs), more budget on topologies that never lock.

### What held us back (process lessons)
- **Comparing against our own incumbent** instead of the per-case competitor bar for weeks; small
  effects on 2–4 cases cannot find a 0.4 gap.
- **Ranking by merit at 35 min** (ρ≈0.01 with the 4 h rank) instead of by *lock events*; the right
  short-run metric was lock-by-35-min (P(final < −0.2 | lock by 35) = 11/11).
- **Treating the design as separable** (motifs, springs, templates) when it is a coupled network;
  every "insert the mechanism" attempt failed; every "transfer a whole locked design" attempt worked.
- **One-seed jumps** (v2's −0.169 shrank to −0.08 with two seeds); the two-stage, two-seed,
  outcome-blind protocol is now standard and caught it.
- **Infrastructure attrition**: SSH MFA expiry stalls observation hourly; age-priority queues;
  qualification windows that expire in the queue (fork2 lost 16 probes); bad nodes; a crashed
  supervisor; zips with directory entries. Each is now guarded (`galvani-generic-launch` memory).
- **We had the right physical picture early** (Oct 8 first-principles note: "deep design = discrete
  skeleton + operating-point phases"; "basins are decided in the first 15–30 minutes") but tested
  it by *constructing* skeletons rather than by maximising *transfer and capture*, and kept
  tuning the main loop instead of the start set.

## 3. Where the remaining gap lives (measured decomposition)

| Term | Before C | After C/C2 | Evidence |
|---|---|---|---|
| Capture (never find a deep basin) | ≈0.08–0.15 | small (2/25 runs > 0; R3 cases 8/9 now −0.32…−0.43) | stage-1/2 readouts |
| Depth inside 4 h | ≈0.2 | **≈0.25, uniform across cases** | 8 h runs deepen the same designs to −0.40…−0.66; fork3 |
| Class ceiling | unknown | not binding yet: our designs beat rank 1 on cases where found (−0.655, −0.619 vs −0.544/−0.514) | 8 h asymptotes |

Per case, C2's R3 bests trail rank 1 by ≈0.25 nearly everywhere; rank 1 has 89% of its gain by
120 min and is flat 120→180 min, i.e. it reaches its depth early. Our post-lock descent is the
bottleneck: locked iterates hover ≈0.09 above their running best, and in fork3 the scheduled LR
(≈0.15–0.18 at lock time) is 5× too large for the basin floor.

## 4. Theory and literature (interdisciplinary)

**Physics** (full text with verified references and CPU probes:
`.journal/day-review-20261011/handoff-research/physics-limits.md`).
- Corrections: the simulator uses λ = 1064 nm; the loss is log10 of the *amplitude* ratio, so a 2×
  PSD gain is −0.15 (the Oct 11 review's "series pair −0.30" and "N=3 −0.35" are PSD slips; the
  arm-count lever is −0.09…−0.18 per added series arm). The 2 kW soft cap forces the arm coupler
  T ≤ 4·2 kW/3.5 MW ≈ 2.3e-3 (measured 2.3e-3), an ≈7 Hz arm linewidth, so broadband response must
  come from signal extraction. No dynamical-stability check exists in dfbench/differometor.
- **The designs are optomechanical, not coherent-light designs.** With coherent light and ideal
  back-action evasion the best possible loss is +0.27 (2 arms at 3.5 MW), +0.18 (3), +0.12 (4).
  Our −0.56…−0.63 is ≈0.85 below that, i.e. ≈17 dB of band-averaged *internal ponderomotive
  squeezing*. Probes on the −0.559 design: all masses rigid (1e9 kg) → +2.80; rigid 200 kg arms →
  20–600 Hz collapses (arm back-action is used at low frequency); light pair 0.01 → 0.02 kg → the
  2–5 kHz band goes −0.45 → +0.04 (the light pair carries the high band); lasers ×0.8 → +0.009
  (a narrow, power-matched cancellation, not ordinary shot-noise scaling).
- "Squeezing is dead" means *injected* squeezing; internal ponderomotive squeezing is the main
  mechanism. Energetic quantum limit (Miao et al. PRL 119, 050801) frames exactly this: the test
  mass as a resource, bounded by losses. The series pair is not an in-band speed meter (its zero is
  below the ≈7 Hz arm linewidth).
- Hard floors: classical laser noise ≈ −1.8 band-averaged (−1.23 at 20–60 Hz); loss limit
  (Miao, Smith, Evans PRX 9, 011053) −1.2…−1.8.

**Optimization / statistical physics** (full text, 22 verified references:
`.journal/day-review-20261011/handoff-research/optimization-statphys.md`; tags [lit]/[derived]/[spec]).
- Post-lock refinement is step-size limited: full-batch Adam's preconditioned sharpness hovers near
  38/η (Cohen et al. 2022), so narrow high-finesse resonances are only reachable at small η; the
  0.09 hover and fork3's −0.065 at η×0.2 fit this (η vs η² scaling not separable yet).
- Post-lock deepening is logarithmic in time: increments −0.046/−0.025/−0.018 per 30 min fit
  c·ln((k+1)/k), c≈0.066, i.e. ≈−0.046 log10 per doubling of post-lock time. Earlier locks and
  faster post-lock descent are worth the same currency.
- Locks behave like rare hits on narrow basins in a flat plateau, not thermal escape (hazard does
  not fall with η); per-start hazard ≈0.22/h for library starts vs ≈0.0035/h for corpus starts.
  Above ≈12 library lanes more library slots buy little; depth and post-lock policy are the levers.
- Restarting non-locked chains pays only if hazard falls with chain age (Luby; successive halving):
  check with a survival analysis of the retained histories before building it.
- Ranked next changes: (1) evaluate an iterate EMA after lock (near free); (2) per-chain post-lock
  LR policy ending in a cooldown to ≤0.002 (current schedule stops at 0.02); (3) periodic
  Newton steps in the top stiff directions from HVPs (gate offline first); (4) clip the update
  instead of the gradient and cap |u| in sigmoid space; (5) recycle non-locked lanes only if the
  survival analysis supports it; (6) PBT-style forking of the best locked chain.
- Simulator facts (agent read of installed code; verify): x64 is enabled globally; length moves
  change only sideband phase (exp(−i2πfL/c)), so microscopic tunings and R≈1 are the stiff knobs;
  the sigmoid already behaves like log(1−R)/log-mass near bounds, so reparameterisation is mostly
  redundant.

**A numerical caveat:** the package's existing L-BFGS polish casts its iterate to float32
(`_lbfgs_polish`), although x64 is enabled globally; earlier "polish gains only 0.002" results may
partly reflect that cast. Candidate G (float64 polish) is built (c38567c3…) but untested; fork3 shows
L-BFGS loses on wall time anyway (5–6 iterations in 9 min), so prefer cheap first-order step-size
control unless an HVP-based trust region proves cheaper.

## 5. Theoretical limit and upper bound

No proven bound, but now an estimate. Plausible best in this grid: **−0.75 to −0.95** (physics
note), limited by how much more internal ponderomotive squeezing is usable: the light pair runs at
0.64 MW of a 3.5 MW cap (lever −0.1…−0.3, low confidence); arm count adds −0.09…−0.18 per extra
series arm; beating −1.0 needs ≥25 dB usable internal squeezing. Measured: rank 1 −0.540 (mean, flat
by 2 h); our best single designs −0.655 (8 h) and −0.627 (4 h). So the class is not at its
ceiling, and the binding constraint for the *mean* remains reaching depth on every topology within
4 h. Treat rank 1 as a checkpoint; a realistic final mean is −0.45…−0.6 if depth-in-4-h is solved.

Physics-derived checks (CPU, from the note): H1 re-lock ≈10 tunings at lighter pair mass
(0.005/0.0017 kg as a stand-in for more pair power): ≥0.1 gain supports pushing pair power, <0.03
falsifies; H3 best per-frequency homodyne angle bounds any output filter; H4 re-lock after laser
×0.8 (fragility); H6 any claim better than −0.8 must show a classical floor below −1.1 in every band;
H7 check optical-spring damping signs (the metric may reward unstable operating points).

## 6. Debate: what to run next (personas)

Run Oct 12 20:40–21:30 Berlin, before H's readout: four independent reviewers, two rounds
(`.journal/day-review-20261011/debate/`: `BRIEF.md`, `round1-*.md`, `round2-*.md`,
**`SYNTHESIS.md`** = resolved plan and the fixed H rule). Resolved:
1. **Post-lock deepening is a ≈0.05/h rate process that step size does not control** (55 runs; flat
   1.5–4 h; bursty clusters of small steps; same rate at 5–10× lower η). The log-time law above is
   rejected. H's gain is a one-time hover harvest (predicted H − C2 ≈ −0.03…−0.04); no H′
   (decay/cooldown/EMA each < 0.01).
2. **No recycling** of non-locking chains (per-chain hazard rises over the first hour). **No
   cloning/PBT**: the run-best rate is unchanged across the 50%/80% selections (−0.060 → −0.058/h),
   and the 0.05 clone jitter ejects clones from the basin.
3. **8 h depth is not reachable in 4 h by refinement.** Depth = depth at lock + 0.05/h × post-lock
   time; the lever left is basin quality at lock (research direction, not a 3-day candidate).
   Selection's all-chain Adam moment reset is real but costs ≈0.005–0.01 (hygiene).
4. **Allocation:** C2 controls on the 20 H stage-2 contexts lacking C2 (outcome-blind first); H
   rule = topology-level Bayesian on H − C2 pairs only (prior N(0, 0.04²); ship iff posterior mean
   ≤ −0.010, P(Δ<0) ≥ 0.80, blind-cohort mean ≤ +0.03; stage 1 = futility only); fresh {H, C2}
   panel only if undecided; freeze bytes Oct 14 12:00; keep a shippable trunk uploaded.

## 7. Next runs (ranked; each with its decision-changing observation)

1. **Read H (≈23:30 Oct 12 stage 1; ≈00:30 Oct 13 stage 2).** *Superseded before readout by the
   §6 rule (`debate/SYNTHESIS.md`); the original rule is reported alongside.* Original rule:
   H − C2 ≤ −0.05 paired (stage 1, 24) and H stage 2 − C stage 2 ≤ −0.05 → H is the final candidate; build `run_data/submission-H-…`
   exactly as for C/C2 (byte-identical zip, validator, manifest) and ask the human to upload.
   Otherwise C2 is final.
2. **If H wins, tune the post-lock rule once** (35-min fork from the same fork3 states, 12 topologies):
   LR×0.1 and per-chain exponential decay to 0.02 vs ×0.2. Ship only if ≥0.03 better on ≥8/12 and
   confirm with one 4 h stage on 25 topologies. Retrieve fork3 states with
   `forks/extract_locked_states.py` (candidate-C histories under `deployments/…malC-113c695e/retained`).
3. **Library flywheel:** harvest every new endpoint < −0.3 (`variants/malC2-lib203/harvest_library.py`)
   into the final package's library before the last build; coverage rescued C's worst miss.
4. **Do not spend slots on:** squeezing, templates, LR/re-lock forks on *plateau* chains, audition
   tweaks, arm-count re-ranking, more budget on never-locking topologies.
5. **Final upload by Oct 15 midday Berlin**, leaving the AoE evening as buffer; update
   `submissions/current/` after the human uploads.

## 8. Operations checklist

- Launch chain (works): `deploy_generic.py prepare` → remote `mkdir -m 700` + upload zip →
  `launch_gate_gapfill.py` → wait for the gate's `individual-terminal.json` → `deploy_generic.py stage`
  → `launch_workers_gapfill.py`. Zips must have **no directory entries** (`zip -X -D … assets/*`).
  Qualification-kind manifests need a ≥36 h start window. Deployer excludes cn207/cn213/cn232.
- Readouts: `tools/remote_pull.sh <deployment> <out.jsonl>` then `tools/paired.py cand.jsonl base.jsonl`.
  Baselines pulled: `tools/malC-113c695e.jsonl`, `malC2-90125a47.jsonl`, `malCs2-6fd97297.jsonl`,
  `malC2s2.jsonl`, `m5n3.jsonl` (refresh with `remote_pull.sh`).
- Never cancel released jobs without the human's explicit OK for exact IDs; never upload without
  explicit approval; record new uploads in `submissions/` (449 → history).
