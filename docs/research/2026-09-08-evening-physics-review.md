# Evening reflection: learn the value of search, not just the current design

September 8, 2026. Independent review of the canonical authority files, the six
September 7 perspectives, the target-value derivation and the completed
EXP098/100 reports. This note does not independently replay their raw numerical
audits. It changes no experiment, cloud resource, submission or frozen gate.

## What the landscape intuition means

The term was **target hitting time**, also **first-passage time**. For topology
G and feasible loss threshold q, define the target set A_q(G) and the first time
an evaluated design enters it. The optimization problem is to discover useful
regions before the compute budget expires. It is not geometric shortest-path
planning: a distant proposal is cheap to write down; evaluating its usefulness
is expensive. The original explanation is in
[search geometry](2026-09-07-search-geometry.md).

For a feasible incumbent q0 and terminal incumbent Q, the exact relation is

`E[q0 - Q] = integral(-infinity, q0) P(Q <= q) dq`,

when expected improvement is finite. Each probability is target attainment by
the deadline. Thus a portfolio that reaches easy thresholds quickly can still
lose on the official four-hour endpoint. Negative losses are possible; zero is
not an established optimum. Threshold grids require explicit spacing and tail
treatment and must not quietly become a different competition objective.
[Local derivation](2026-09-07-target-value.md).

This gives the right meta-learning target: expected **additional terminal
improvement** from an action, conditional on the full search state and time left.
Actions might continue a lineage, introduce a donor or allocate another block.
Incumbent improvement alone omits the opportunity cost of displaced continuation.
A population, its moments, histories, RNG and event schedule all affect value.
Current loss, physical margin and future search value are distinct quantities.

COCO supports target-attainment runtime as an assessment lens. Extreme-bandit
theory warns that selecting for the best single outcome differs from selecting
for mean reward and can depend on horizon. Neither supplies a turnkey guarantee
for our interacting, evolving chains.
[COCO](https://arxiv.org/abs/1605.03560),
[Nishihara et al.](https://proceedings.mlr.press/v51/nishihara16.html).

## What today established

| Question | Observation | Consequence |
|---|---|---|
| Is the complete native recipe competitive with our submission? | Six development topology pairs favor native | Keep the complete recipe as the development reference; one component is not identified as the cause |
| Is removing decay useful inside that recipe? | EXP096 fixed LR loses both tested endpoints | Retain native decay in the candidate; do not infer that every decay schedule is optimal |
| Does current merit reliably beat native forecast selection? | EXP098 wins one of two contemporaneous repeats; both historical signs reverse | Its frozen gate fails; close that modification and retain native |
| Did prediction improve by using stable coordinates? | EXP100 bounded scaling reduces macro-MAE by70.03%,8/8 groups | Retain bounded scaling as a measured preprocessing lesson |
| Did the physical features establish useful transferable physics? |9.44% over bounded raw features, only3.67% over the best ridge baseline; gate fails | Stop that encoding pilot; no optimizer benefit and no broad disproof of physical reasoning |

Evidence: [EXP098 terminal decision](../../research_artifact/evidence/reports/exp098_terminal_paired_decision_2026-09-08.md),
[EXP100 terminal report](../../research_artifact/evidence/reports/exp100_scaling_physics_terminal_2026-09-08.md),
and current [STATUS](../../STATUS.md). The six-pair development result is a
whole-recipe result. The two-repeat signs are not a confidence interval or proof
that all changes are ineffective. Their variability makes small differences
less persuasive and contemporary controls more valuable. The cause of every
trajectory difference has not been isolated.

These experiments achieved their decision purposes even when the intervention
failed. We learned which additions are presently unsupported. That is different
from validating the broader learned-search program, which remains untested.

## How the physics research aligns

Three uses of physics must remain distinct. **Representations** can respect
bounded parameters, periodic angles and shared component roles. **Constraints**
use actual coupled powers and exact feasibility. **Search principles** concern
joint coherent starts, local conditioning, exploration, refinement and time.
None requires generating a new topology. A policy can share a rule across fixed
topologies while choosing different continuous parameters for each one.

The corpus contains successful optimized designs, not unbiased random starts or
observations on both sides of every feasibility boundary. Predicting their
quality does not tell us which new start will improve most after refinement.
Nor can ordinary traces label what an unused action would have achieved. Native
checkpoints omit extrapolation history and charged initial-screen time; they are
not ready-made complete counterfactual restart states.
[ML review](2026-09-07-six-perspectives/machine-learning.md),
[synthesis](2026-09-07-six-perspectives/synthesis.md).

The most directly relevant optical paper, SPROUT, itself distinguishes its
supervised surrogate from conventional PINNs: it lacks a simple residual law for
the aggregate sensitivity/power outputs. It verifies proposals using Finesse
and retrains on model-exploiting examples. Its millions of labels and CPU
finite-difference baseline differ materially from our GPU autodifferentiable
Objective. The useful transfer is deliberate sampling and exact verification,
not its reported speedup or a claim that a small PINN replaces our solver.
[SPROUT, Sections1.1 and2.4](https://arxiv.org/html/2511.19364v1).

The geometric decoder paper represents surfaces and still uses the real CFD
solver during optimization. Our existing bounded optical vector needs no mesh
decoder. A lower-dimensional learned decoder can restrict useful directions;
using it only to propose starts and refining in full coordinates is a smaller
hypothesis. Those conclusions were developed in the prior
[manuscript review](2026-09-07-six-perspectives/neural-geometry-transfer.md).

The strongest next causal question is therefore whether donors preserve useful
**joint parameter relationships**, beyond placing individual parameters near
good marginal values. If so, future representations should preserve those
relationships. A new neural model should follow that evidence, not substitute
for collecting it.

## One bounded third-lane diagnostic

**Recommendation, not a preregistered or launched experiment:** a short,
contemporaneous intact-versus-scrambled donor comparison. This narrows the
[professor's P2 proposal](2026-09-07-six-perspectives/physics-professor.md) to
initial proposal quality and short refinement. It cannot answer P2's four-hour
whole-recipe question or nominate a changed submission.

- Use existing development topologies377/379, their documented base identities
  and separate optimizer/proposal seeds. They are reused development groups;
  they must not be called fresh transfer or confirmation data.
- Build the same native16-row bounded donor matrix D. The intervention permutes
  its rows independently in each target coordinate using one separately frozen
  permutation seed. Every coordinate's empirical marginal is preserved exactly;
  cross-coordinate relationships are disrupted. Hash both matrices and assert
  coordinate-wise sorted equality before any scored comparison.
- Use the same native jitter generator,1024-candidate screen and selection rule
  in both arms, with equal screen evaluation budgets. The unchanged main RNG
  must not be consumed by the permutation. Record the evaluated pools: finite
  sampling multiplicities mean their marginals need not remain identical.
- Give each arm exactly25 scored minutes, including donor preparation, screening
  and logging. Use the same frozen local-refinement dynamics in both arms and
  explicitly omit later population replacement/selection in this diagnostic.
  Do not compress the native four-hour event schedule into25 minutes and call
  that a native result. Separate processes, shared allocation/runtime, and
  reversed arm order between the two topologies reduce avoidable asymmetries.
- Four arms consume100 science minutes. Cap smoke at5 minutes and science
  allocation at145 minutes, leaving45 minutes of science setup/compilation
  allowance:150 minutes total on one A100. The cutoff applies to the third lane
  itself, and no successor is implied. If the established harness cannot support
  this exact isolation and budget without risky surgery, defer this diagnostic.
- Persist donor/role identities, input/screen hashes, every evaluated loss and
  exact feasibility, per-lineage identities and bests, counts, timestamps and
  initial/final parameters. These supply prospective labels for this specific
 25-minute continuation, not alternative late-stage actions or four-hour value.

Primary proposed descriptive contrast is scrambled minus intact25-minute best
feasible loss for each topology. Freeze a practical hypothesis gate before
launch: both deltas positive and mean harm at least0.02 support useful joint
information at this horizon. Mixed signs or smaller effects reject that stated
robust short-horizon claim. Any no-feasible arm is retained explicitly rather
than assigned an invented finite penalty; it prevents the finite-delta gate and
is interpreted separately as a feasibility result.

Record initial feasible fraction and first hitting times at a small set of
thresholds frozen before scoring. If damage is entirely feasibility-related,
the conclusion concerns donor compatibility, not improved local geometry.
Distance between parameter vectors is not a demonstrated basin identity.
No result automatically authorizes another encoding, surrogate model or
selection-policy variant. This diagnostic measures a physical prior and creates
better labels while the two main lanes protect the final-candidate decision.

## Research direction after the deadline decision

First retain structured proposals plus exact full-space local refinement. Then
collect prospective continuation labels with complete state and topology-level
splits. Test simple calibrated predictors against current loss and linear
baselines before neural action values. Only after matched alternative actions
show useful, reproducible differences should a controller be trained and tested
under its own induced trajectories. This is a staged route toward generalizable
budgeted search, with separate evidence required at every step.
