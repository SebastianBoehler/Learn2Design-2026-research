# Independent physics review: second architecture panel

2026-09-22. Prepared independently of the other new expert notes and the
provisional postcurve redesign. No cloud operations or source changes.

## Evidence and physical contract

This review uses the complete four curves/endpoints, hashed non-evaluation files,
and event/state checks in
`run_data/architecture-search/complete-results-20260922/review-evidence-partial.json`.
The bulk per-evaluation arrays are still downloading. The additional
`trajectory-diagnostics-partial.json` contains descriptive slot reconstruction,
not a causal replacement ablation or full raw closure.

| Policy | Case423 delta to native | Case424 delta to native |
|---|---:|---:|
| QN | +0.310632 | +0.263554 |
| BASIN | -0.024422 | +0.009256 |
| Fixed proposals + native Adam | -0.563193 | +0.035570 |

QN reaches its final best at21.73min/14.31min and then stagnates. Accepted
curvature updates and hundreds of restarts prove activity, not useful escape.
BASIN424 leads at30/50/60min, before its first replacement, then loses at4h.
BASIN423 trails slightly at30–60min but wins at2–4h. Its winning slot was
replaced at62.07min; the protected anchors finish at best0.431214 versus
0.332261 for scouts. BASIN424's winning replacement improves only slightly on
its best protected anchor:0.160931 versus0.161763. This is evidence that a
replacement lineage can matter, not proof that replacing that slot improved
what its original trajectory would have achieved.

UIFO optimizes continuous parameters on a supplied fixed optical topology.
The documented model includes quantum, amplitude and frequency noise, a
broadband sensitivity loss relative to Voyager, and independent physical power
feasibility. Public context includes bounds, component/property pairs and the
problem specification. Relevant tunables span reflectivity, tuning, lengths,
mass, laser power, squeezing dB and squeezing angle. Tied parameters are single
coordinates, not independently movable copies.

A coupled optical network can have narrow resonance features, correlated
parameter effects and competing noise contributions. This makes multiple
attraction regions and anisotropic conditioning plausible. We have NOT
identified an optical spring, a particular noise source, a resonance crossing,
or a dark-port transition in any winning trajectory. Scalar loss plus a
parameter vector cannot establish that mechanism. The public aux interface
returns sensitivity loss, penalty, feasibility and powers; ordinary aux calls
return the gradient of TOTAL loss, not gradients of individual aux fields.
There is no documented frequency-resolved residual/Jacobian interface here.
Do not design Gauss–Newton on an imaginary spectral residual API.

The supplied topology cannot be replaced, and its dimension/bounds cannot be
changed. In particular, a phase-like property name alone does not establish
an exact periodic equivalence. No modulo wrapping, gauge quotient or pruning
of an optical component is justified without a separately verified public
model identity. Exact reflectivity endpoints remain legal box coordinates.

## Recommendation 1: relaxation-based basin transitions

**Rank1 for the next implementation.** Search over the utility of locally
relaxed configurations rather than their instantaneous loss. Preserve a
long-lived population simultaneously, because fixed423 and BASIN423 show
that short-horizon ranking can reverse. This is a whole optimizer policy,
not a trained selector or a final curvature-polishing stage.

A concrete first version:

1. Use the existing matched1024-point native screen and its16 starts. Keep
   the same public Objective, score, initial pool and four-hour deadline.
2. Eight protected chains run the complete native noisy-Adam schedule to
   the deadline. They are not ranked out. Eight basin walkers use the same
   gradient machinery but deterministic local relaxation between hops.
3. Each walker first relaxes256 gradient updates. Its best feasible point
   becomes its parent. If none is feasible, retain its lowest-penalty point
   as a feasibility-restoration parent; never call that a scored incumbent.
4. Propose a perturbation around its own parent; alternate full-vector and
   single-property-group perturbations, grouping solely by public
   `optimization_pairs`. Use Gaussian logit displacements with RMS0.4 over
   moved coordinates, with independent draws and no inferred phase wrapping.
   This deliberately changes a coupled subset rather than always disturbing
   all optical roles. It is a hypothesis, not a claimed symmetry operation.
5. Reset only the trial's local optimizer moments. Give every proposal256
   gradient steps before deciding. Store its best feasible point and state,
   not merely its final iterate. Trial evaluations are ordinary scored calls.
6. Accept a feasible trial if its best loss improves its parent. For the
   four warmer walkers, also allow uphill acceptance with probability
   `exp(-(trial_loss-parent_loss)/T)`, T=0.01,0.03,0.1,0.3 respectively;
   the other four use T=0. These temperatures are proposed search scales in
   loss units, not physical kelvin. A feasible parent cannot be displaced
   by an infeasible trial. Two infeasible states compare physical penalty,
   and acceptance there is downhill only. Retain the best feasible archive
   independently of acceptance.
7. On rejection restore the saved parent; on acceptance save the relaxed
   trial as the next parent. Each new hop starts a fresh local relaxation.
   No additional hopping after180min: remaining time refines each walker's
   best feasible archive. Protected chains have never been interrupted.
8. Batch all16 active points into the known gradient batch4; no speculative
   line searches, Hessians or duplicate padding. Save parent/proposal/relaxed
   state, acceptance, lineage, moment reset and exact scored cost.

These numerical choices are a proposed first policy, not evidence-optimal
hyperparameters. The substantive departures from BASIN are saved-parent
acceptance AFTER controlled relaxation, recurrent reversible transitions and
uphill exploration. BASIN previously replaced selected scouts unconditionally
at two wall-clock events. This proposal does not claim novelty for basin hopping.

**Causal hypothesis:** useful global moves often have poor raw loss but good
post-relaxation utility. Short local descent removes immediate perturbation
cost; maintaining multiple parent basins plus non-greedy transitions improves
access to productive basins without continually erasing all long-lived chains.

**Decisive later ablation:** same initial points, batches, proposal stream,
256-step blocks and total runtime; select/reject trials by pre-relaxation
loss versus post-relaxation loss, charging both arms the same trial refinement
work. A second experiment can isolate uphill acceptance with T=0 everywhere.
Do not combine those attribution questions with the initial four-run policy
comparison and claim both were identified.

**Risks:**256 steps may be a bad proxy for4h potential; warm moves may waste
budget; property groups can still break coupled resonances; half-width native
anchors are not a complete native baseline. A restored parent is unchanged
while its rejected trial consumes time. Therefore the policy has no guaranteed
endpoint bound relative to native. If proposal descendants rarely improve
parents after refinement, or useful transitions require hours rather than
minutes, this design should lose priority. The existing frozen stalled-chain
and EXP113 failures make this important: state-correct replacement is not gain.

## Recommendation 2: direct bounded-coordinate spectral projection

**Rank2, more distinct geometry test but lower empirical support.** Replace
sigmoid-space local dynamics with a population of projected spectral-gradient
searches in normalized physical coordinates. Exact box boundaries become
reachable and do not acquire the sigmoid derivative factor u(1-u).
The hypothesis is artificial coordinate conditioning, not a new physical
noise model. Current data have not established saturation as the QN cause.

Concrete first version:

1. Start from the same16 physically identical native starts; keep public
   Objective in bounded mode. Normalize each coordinate by its exact bounds
   to u in[0,1]. Do not add log scaling or phase wrapping in this first test.
2. Chain-rule gradients are `(upper-lower)*physical_gradient`. Each of16
   independent chains holds one Barzilai–Borwein spectral step length,
   initialized to make the first projected displacement at most0.02 in
   infinity norm. Positive `s dot y` updates use `(s dot s)/(s dot y)`
   clipped to[1e-6,1e2]; nonpositive curvature retains the previous length.
3. Form `d=clip(u-alpha*g,0,1)-u`. Cap its infinity norm at0.05. Evaluate
   one trial `u+d` per chain using the fixed value batch8. Accept if finite
   and `f_trial <= max(last8 accepted f)+1e-4*(g dot d)`; otherwise retain
   state and halve alpha for the next iteration. There is no inner
   eight-round backtracking loop and no padding from independent completion.
4. Use total public loss for this search acceptance and retain the scored
   archive using actual physical feasibility. Projecting onto the box DOES
   NOT project onto power feasibility. Record that distinction explicitly.
5. At60/90/120/150/180min replace the four worst eligible chains from the unchanged
   screen pool, without replacement, ranked by existing native selection;
   protect each lineage for at least60min. Preserve12 continuing chains.
   No new replacement after180min. There is no L-BFGS matrix or relay stage.

This is a bounded one-trial derivative of spectral projected gradient, not
the published full line-search algorithm and not covered by its convergence
proof. Nonconvex power feasibility, singular/nonsmooth regions and a finite
wall-clock budget further prevent global-optimum claims.

**Decisive later ablation:** compare bounded versus logit coordinates with
otherwise matched population width, screen, projected/trust displacement
scale, restart times and cost. Record saturation, physical displacement,
projected-gradient mapping and feasible progress per second. Small logit
gradients with substantial bounded projected-gradient mapping would support
a representation bottleneck; small values of both would not.

**Risks:** a scalar spectral step may be poor in an anisotropic optical
network; acceptance value calls reduce useful gradient throughput; exact
reflectivity0/1 can create numerically singular designs; projected steps can
repeatedly hit infeasible power regions. EXP082 lost all three full curvature
pairs, and QN now loses both cases, so another expensive local-curvature
routine is not the default recommendation. This version's distinguishing
condition is bounded geometry with all16 chains and bounded trial cost.

## Meta-learning and choice of next decision

Neither initial implementation requires training. Do not train a topology
initializer from these four curves. EXP056–062 rejected static role/donor
initializers; EXP121's selected allocation failed its45min gate. Those failures
weigh against treating immediate loss or a short probe as a reliable final
utility label. They do not forbid learning from later complete trajectories.

For a later transition policy, use labels `(parent context, action, refinement
cost, feasibility recovery, best-feasible improvement by remaining horizon)`.
Include rejected proposals, delayed improvements and right-censored trials;
absence of improvement before a trial is stopped is not proof of zero future
utility. The raw arrays help reconstruct role-wise displacement, feasibility
and optimizer states; the complete curves already answer who improved when.
Counterfactual value of an untried continuation still needs intervention data.

Split training/selection by base/topology, not by checkpoints or evaluation
rows. Reused423/424 are development; a topology-disjoint untouched panel is
required after freezing a winner. Check preprocessing/donor exclusions against
that panel. A graph encoder over public component/parameter context is a
possible future architecture, not an immediately justified training project.

The authorized next two-policy/two-case comparison should report full feasible
endpoints against both native and fixed-proposal controls,20/30/50/60/120/240min
curves, wall-clock cost and lineage activation. It establishes policy effects
on two reused cases, not component causality, robust generalization or top3.

## Primary sources and applicability

- [Wales and Doye, basin hopping](https://arxiv.org/abs/cond-mat/9803344):
  local minimization changes the landscape used for transitions. Our finite
  Adam blocks are approximate relaxation, not the exact local-minimum map
  assumed in the motivating construction; molecular results do not predict
  UIFO gains.
- [Birgin, Martinez and Raydan, spectral projected gradient](https://www.ime.unicamp.br/~martinez/bmr.pdf):
  projection and nonmonotone steps motivate the alternative. The complete
  theorem's smoothness and line-search assumptions are not asserted here.
- [Krenn, Drori and Adhikari, detector discovery](https://arxiv.org/abs/2312.04258):
  an overcomplete interferometer search space can expose unconventional
  designs. Our competition provides a fixed topology and a restricted public
  Objective, so topology discovery and simulator rewrites are unavailable.
- [Klimesch et al., Nature review](https://www.nature.com/articles/s41586-026-10898-6):
  useful framing separates search space, simulator, objective and exploration.
  Only legal representation and exploration choices are adjustable here.
- [Danilishin and Khalili, quantum measurement theory](https://arxiv.org/abs/1203.1706):
  grounding for coupled optical response and quantum measurement tradeoffs;
  not evidence that a specific noise mechanism caused our observed curves.
