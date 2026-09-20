# Adversarial review: reset-consistent Adam age and Friday plan

Review scope: local source inspection, analytic arithmetic and primary papers.
No optimizer implementation, cloud inspection, panel evaluation or campaign
authorization occurred. This is a proposed contribution with a falsifiable
mechanism, not a validated candidate or evidence for a particular rank.

## Mechanism: plausible, with a crucial numerical correction

The native source updates moments at lines 1058–1059 and bias-corrects both with
the global `step` at lines 1060–1061. Selection clears moments at lines
1229–1241; kicks clear their slot mask at lines 1349–1350. Resetting correction
age when those moments clear restores the initialization correction described
by [Kingma and Ba, Adam, Algorithm 1 and Section 3](https://arxiv.org/pdf/1412.6980).
This is a concrete consistency change inside an attributed public algorithm.
It might reduce useful aggressive exploration as well as harmful overshoot.

**Actual native betas are `(0.9, 0.99)`**, inherited from the constructor;
the baked recipe does not override them. Do not substitute the Adam paper's
usual second beta of 0.999. For a constant nonzero gradient after zeroing moments
at an already large global step, ignoring epsilon, the native update divided by
learning rate is `(1 - 0.9**k) / sqrt(1 - 0.99**k)`. It is approximately **1.0 on
the first update**, reaches **2.131078349 at update 13**, then tends to 1.
Fresh local-age Adam gives magnitude 1 in this simplified example. Thus the
prediction is suppression of a short post-reset overshoot, not a 3.16-fold
first-step explosion. Real gradients and changing global learning rates require
direct measurement; the constant-gradient result is not a performance forecast.

[Ellis et al., Adam on Local Time, NeurIPS 2024](https://proceedings.neurips.cc/paper_files/paper/2024/file/f2733d3b0dde1d74995f35a9cf442d38-Paper-Conference.pdf)
reset correction time while retaining moment estimates across RL target changes.
Our proposed age follows the native implementation's existing moment resets on
optimization slots. It should be attributed as an application of reset-aware
bias correction; it does not invent local clocks and is not Adam-Rel itself.
The paper's RL wins do not predict this stationary physical optimization result.

## Event and implementation gates

- Initialize each slot age to zero; increment once when its moment recurrence
  runs, before calculating its correction. The first recurrence after a reset
  must use age 1. Broadcast denominators over parameters as `[B, 1]`.
- Default baked `select_keep_moments=False` clears **all slots**, including
  surviving elites. Reset all corresponding ages, not only replaced chains.
  If supporting the existing true branch, reset exactly `replaced` there.
- Kick age resets must use the exact `kick_idx` mask that clears moments.
  Native code may clear requested slots even when fewer donor candidates were
  actually injected. `n_new`, donor count and changed-coordinate detection are
  not authoritative reset masks.
- Selection and kick can occur in one loop. Preserve their existing order;
  resetting overlapping ages twice is harmless. Do not add a second increment.
- NaN rescue moves coordinates but retains moments. It must not reset age.
  Age still increments for that loop because the moment recurrence, including
  sanitized zero-gradient decay, occurred before rescue.
- Keep global `step` unchanged for RNG, diagnostic cadence and other native
  behavior. Keep wall-clock progress and learning-rate schedules unchanged.
- Native checkpoints save `m`, `v` and global `step`, but no local ages.
  Either persist/validate age in a new format or explicitly reject resumed runs
  for this bounded candidate; never infer age from global step after a resume.
- Changing scalar Python powers into JAX array powers can introduce numerical
  differences before any reset. Test no-reset updates against native in the
  actual dtype/backend and record the tolerance. Do not assert bitwise identical
  pre-event trajectories from mathematical equality alone. Test age transitions
  and unchanged global RNG calls independently of chaotic final trajectories.

These gates need synthetic finite-gradient, nonfinite-gradient, partial-mask,
all-slot, overlapping-event and zero-reset cases. They are cheap and more direct
than spending GPU hours to discover an off-by-one or an incorrect mask.

## Ninety-minute prefixes: useful smoke, weak scientific elimination

The baked full schedule selects at 50% and 80%: **120 and 192 minutes**.
Ninety-minute prefixes cannot exercise selection resets. They include adaptive
deme-0 kicks and the scheduled deme-1 kick at 32% = **76.8 minutes**, leaving
13.2 minutes afterward. The fixed event must be evidenced, with reset slots,
age trajectories and update-size diagnostics around it; an absence of events
makes a prefix uninformative about the proposed mechanism.

Keep the nominal objective horizon at 14,400 seconds. A separate recorded
5,400-second diagnostic stop must not compress progress to a 90-minute schedule.
Label its output as a prefix; a four-hour endpoint validator must reject it.
Account for screening, instrumentation and synchronization in its scored time.

Two opposite-order pairs on reused 383/384 cost six science GPU-hours. They can
expose numerical failure, implementation errors, excessive overhead and severe
short-horizon harm. They cannot identify a four-hour winner or validate selection
behavior. Historical late reversals make a loss-based prefix kill scientifically
weak. A frozen gross-harm threshold is defensible only as a **resource-allocation
decision under the deadline**, acknowledging possible false rejection. State
the exact threshold before results; do not equate its failure with a universal
rejection of reset-consistent age. A small early loss or lead should not decide.

If the mechanism passes these checks, two fresh 385/386 full pairs use sixteen
science GPU-hours and expose both selection events. Both negative deltas and
mean at most −0.02 is a conservative development gate. It remains n=2 with one
optimizer seed per topology. Starting full scoring at Wednesday23:30 implies
Thursday07:30 science endpoints; around08:00 assumes no more than30 minutes of
remaining overhead. Starting an allocation at23:30 is a later scoring start.
Late preparation or queueing must move the forecast instead of shortening arms.

## Confirmation and deadline risk

The separate concurrent-pair review provides the 20-hour crossover calendar.
Use fresh processes and fixed environments, no learned state or optimizer state
across topologies, a frozen compilation-cache policy, and durable independent
results. Across five alternating blocks, a constant additive lane difference
still contributes one fifth of its magnitude to the arithmetic mean. There is
no within-topology lane-swap repeat. Equal normalized package bytes and GPU class
reduce runtime confounding; they cannot remove co-tenancy or numerical drift.

The proposed panel gate—mean at most −0.01, at least four strict wins, worst harm
at most +0.02, and every leave-one-out mean negative—guards against a single
hero topology and one large regression. `median<0` is redundant given four
strict wins but harmless. Freeze all criteria before the first panel result.
They are engineering acceptance criteria, not a calibrated significance test;
five groups and lane confounding cannot certify top3/top10 or H100 transfer.
The panel's −0.01 practical threshold is looser than development's −0.02; state
that deliberately, rather than calling every individual threshold stricter.

No panel result may trigger retuning, selective retries or replacement seeds.
An invalid arm makes confirmation incomplete. The planned science cost across
all three stages is **62 GPU-hours**; the confirmation stage alone requests at
most **44.166667 allocated GPU-hours** under two22h allocations plus two5min
smokes, leaving7.833333 hours of its40+12 envelope. Earlier-stage overhead must
be separately budgeted. Freeze the candidate by Thursday09:00; first confirmation
scoring after10:15 jeopardizes the Friday07:00 science /08:00 readiness promise.
The sequence has little slack for debugging after the full development result.

The defensible claim is an attributed, tested incremental intervention if every
gate passes. Top3 remains the objective and top10 the minimum target; neither
is guaranteed by these development or confirmation outcomes.
