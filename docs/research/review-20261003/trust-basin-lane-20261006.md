# Sixth lane: measured trust-region L-BFGS basin search

Preregistered October 6, 2026. Status: preparing, not GPU qualified or submitted.
Campaign MTB-20261006 is independent of original OCTOBER3B and GADE-20261005.
The human authorized one additional GPU and completion by October 7 at 20:00
Europe/Berlin, including retention. Combined maximum is six GPUs. The new lane
does not change any earlier source, allocation, budget or cutoff.

## Evidence and decision

[GADE diagnosis](gradient-de-diagnosis-20261006.md) found initial-donor endpoints
on S2/S3, mostly nonfinite update gradients, early projection onto physical bounds
and stalled parent positions. These are measured symptoms. Chart/update choice
and absent recovery are leading explanations, without isolated component causality.
MTB tests a different local search and explicit recovery policy. It has no Adam
or differential-evolution loop. Better endpoints remain a hypothesis.

The decision-changing gate is productive 600-second qualification: feasible
measured improvement, valid curvature information and continued healthy search.
Qualification demonstrates execution and improvement on its own case, not
four-hour performance. Failure denies every science arm without replacement.

## Fixed method

Use the public Objective with its linear sigmoid mapping, x64 and bounded logits
in [-24,24]. Public, hash-bound donor mapping supplies 128 initial designs.
Screen these and 896 logit perturbations using only scored public calls. The
perturbation standard deviations cycle through 0.05,0.2,0.6. Gradient-evaluate
the best 64 feasible screen designs. Select 16 with finite feasible loss and
finite gradients. Fewer than 16 healthy basins fails initialization.

Each basin uses limited-memory BFGS with six measured secant pairs. Its proposal
has maximum logit-coordinate displacement equal to its radius: initially0.05,
minimum1e-6, maximum0.2. A nonfinite or non-descent secant direction uses the
declared negative-gradient direction for that proposal. Accept only a finite,
physically feasible trial with finite gradient, positive measured improvement
and improvement at least1e-4 of the positive linear predicted improvement.
An accepted pair enters curvature memory only when y-transpose-s exceeds
1e-10 times max(s-transpose-s,1e-30), with positive y-transpose-y.

Rejecting a trial keeps the accepted position, loss, gradient and curvature
unchanged and halves its radius. Acceptance clears rejection count and advances
the state; measured/predicted improvement above0.75 doubles the radius up to0.2.
Invalid derivatives are rejected, never silently converted to zero.

After32 consecutive rejections, or an exactly zero gradient, renew up to two
stalled basins per generation, excluding the current best basin. Renewal
alternates a ranked screened donor plus0.1 logit noise and a public component
block perturbation of the current best basin with0.5 logit noise. Only finite,
feasible designs with finite gradients enter renewed state. Renewal resets the
basin's optimizer memory, radius and age; it may accept a worse local loss to
explore another basin. The global incumbent retains every timely feasible
visit, so renewal cannot erase the recorded best endpoint.

Value calls use batch8 and gradient calls batch4, padded with the final design.
Warmups and public context/donor mapping precede logging; all instance scoring
occurs after start_logging. Qualification and science use this same search
policy. No negative-target, plateau or other early stop truncates science.

## Cases and resources

One own qualification: topology143798382, optimizer506000, ten source powers,
600 scored seconds within a nominal14400-second Objective. It must produce
at least one measured improving step, one admitted valid curvature pair, two
retained local transitions with continuation, and improve the initial screened
global best by more than1e-6*max(1,absolute initial best).

Five full14400-second science arms, fixed order: W1L1,W1L2,W1L3,W2L3,W3L2.
Use their exact retained public bases, topology seeds and initial optimizer
seeds. Reuse historical N anchors; no new N allocation. Three cases challenge
GADE's poor completed contexts; W2L3 and W3L2 broaden the exposed development
panel. These outcomes informed design. Initializers and allocation dates differ.
Report signed MTB-minus-N differences and the equal-case mean only after all
five complete. Keep individual cases visible. No fresh-population ranking,
component causality or automatic submission/promotion follows.

Own CPU manager requests30h/1CPU/4GiB with no GPU. Own infrastructure requests
one A100/4CPU/32GiB for240seconds. After its own source-bound qualification,
one GPU allocation requests86400seconds/24h, including qualification and science.
Total ceiling86640GPU seconds=24h4min; actual science is20GPUh.
Qualification caps1440participant+60validator; each full arm16200+600;
900seconds remain for bookkeeping. This is a cap, not a throughput prediction.

Absolute science/own-validation finish is October7 19:15Berlin; final45min
are reserved for retention before20:00. Latest actual full-GPU start is
October6 19:15Berlin. The CPU manager's actual start imposes an additional
earlier finish of start+30h−240s, capped at19:15. Full24h admission must fit
that bound. Slurm's CPU-manager deadline also requires its30h request to fit.
Capacity was checked at11:57Berlin: no immediately eligible A100 slot. Queued
admission is permitted; a pending estimate is not a start or assurance of fit.

## Frozen evidence and validation

Freeze own source, package, public contexts, assignments, authority and fresh
nonce before launch. Fork the retained GADE controller only for control-plane
structure; its method and exact validators remain unchanged. Use a distinct
remote root /mnt/lustre/work/gehler/gfh527/learn2design/mtb-20261006 and the exact
mlcloud-galvani/galvani/gfh527/gehler/a100-galvani/normal target and qualified
Python executable. Own infrastructure, runtime probes, zero-entry source clocks,
qualification and stage validators run on cluster and survive SSH expiry.

Retain raw loss/feasibility histories, measured call offsets/times, dense
qualification transitions, the first32 and every32 science local steps, every
renewal, full final state, logs, driver, source and terminal/accounting records.
Replay raw samples, acceptance/curvature/renewal decisions, copied accepted
continuations and endpoint exactly. Preregister state/proposal floating
arithmetic comparison at64binary64 eps*max(1,absolute compared magnitudes).
Shapes, integer/boolean arrays and nonfinite patterns remain exact. This is
MTB's declared numerical gate, not bitwise state identity. It does not relax
the earlier frozen GADE validator. Report that distinction with each result.
Analysis and isolated replay make zero new Objective calls.

Preserve every prior source/raw bundle and submitted N366. No automatic retry,
replacement, rescheduling, cancellation of released jobs, extra spending,
extension, cleanup, upload, commit or push is authorized. At a cutoff reconcile
the exact immutable jobs; preserve incomplete evidence without inferring success.
