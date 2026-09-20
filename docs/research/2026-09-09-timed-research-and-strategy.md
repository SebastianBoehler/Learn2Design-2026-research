# Round2: measured research and submission strategy

September9,2026. Proposed strategy, not a frozen candidate or launch authority.
The [all-experiment retrospective](2026-09-09-all-experiment-retrospective.md)
was completed first. Fresh research then ran from **16:01:28 to16:11:37UTC**
(**18:01:28–18:11:37CEST**): **609seconds,10minutes9seconds** measured with the
clock tool. No sleep was used. Parallel readers' minutes are not added to this.
The later writing, planning and review time is outside this research measurement.

## What was read and what changes the decision

The block began with current competition contracts and ELO/RL2CO methods, then
optimizer-reset theory and pseudocode. Parallel readers examined optics and
allocation papers; the parent inspected their findings and primary methods during
the final two minutes, checked native reset sites, and calculated its transient.
Detailed source-reading scopes/times are in the
[optics note](2026-09-09-primary-research-optics.md) and
[allocation note](2026-09-09-primary-research-allocation.md).

**ELO,July2026.** A failure-aware resume buffer exposes learned optimizers to late
states; progressive expert guidance separates update direction and magnitude.
The buffer must retain optimizer and PES state. Its reported4h23m/6h25m training
costs are median-step extrapolations on tiny8×8 image tasks, not optical training
budgets. Buffer-only training can become unstable. Read methods§3, limitations
and AppendicesA,C,D. [Primary paper](https://arxiv.org/html/2607.06772v1).
Our deduction: its difficulty recurrence `V=max(0,V−loss_improvement)` remains
identically zero if fed our monotone best-feasible incumbent. We need actual
trajectory loss, a matched failure definition and full continuation states.
This supports collecting difficult states later, not training an optical policy
from the incumbent histories tonight.

**RL2CO,September2026.** A recurrent policy chooses optimizer and commitment
duration, with a designed transfer of point and search scale. The four-optimizer
portfolio and100 training functions are selected to expose an oracle-selection
advantage. The reward measures area under a log-evaluation convergence curve;
training uses62,500 episodes by the published round/context/realization counts.
The authors identify wall-clock durations and costly simulations as future work.
Read methods§3, results§4 and implementation AppendicesA–C.
[Primary paper](https://arxiv.org/html/2609.01811v1).
Our deduction: first show a useful action portfolio against native, then learn
when to use it. Native beating our old method6/6 does not establish that all
possible actions lack value, but gives no evidence for that two-method selector.

**Adam and local correction time.** Adam initializes moments and correction time
together. Adam-Rel later resets correction time while retaining moments at RL
target changes; it does not establish the sign of an optical-search intervention.
[Adam,Algorithm1](https://arxiv.org/pdf/1412.6980),
[Ellis etal.,NeurIPS2024,§§3–5](https://arxiv.org/html/2412.17113v1).
SPAM uses periodic moment resets, clipping and warmup in LLM training; its
pseudocode retains global correction time. These are distinct interventions,
not a consensus that any moment reset must change time.
[SPAM,§3 and AppendixC](https://proceedings.iclr.cc/paper_files/paper/2025/file/7a70ad3d9c704fb9b81b5c69eda722dc-Paper-Conference.pdf).
The candidate below changes only correction age at existing clear events;
neither the local-clock principle nor Adam is claimed as our invention.

The new optics papers motivate proposal-selection utility and response-space
models, but their datasets, simulator interfaces and compute do not establish a
Friday-ready generator. FT-PFN/CFBO motivate cost-aware outer experiment design;
their continuation assumptions are unproven for native checkpoints. See the two
source notes for full contracts and cheaper falsification studies.

## Current official contract reverified

Both current official [submission documentation](https://raw.githubusercontent.com/artificial-scientist-lab/Learn2Design-2026/main/docs/submission.md)
and [scoring documentation](https://raw.githubusercontent.com/artificial-scientist-lab/Learn2Design-2026/main/docs/scoring.md)
specify **10 new hidden topologies**,4h scored per topology, on H100SXM5/80GB,
with a4h30 container cap. Historical Round1 rank losses cannot predict Round2.
The public [competition API](https://submit.learn2design2026.com/api/competitions/4/)
was captured at16:02:48.545591UTC: phase13 ends September13,11:59UTC/13:59CEST.
Evidence: `run_data/round2/portal-20260909-research.json`,SHA256
`097230a8efe909a54314bf04f8f44a939319ffe82c59e17151e4655bd883583e`.

Public metadata and instance-independent preparation precede `start_logging()`;
target evaluation, adaptation, custom target compilation and post-start logging
consume the score clock. Documented Objective-provided pre-start warmups remain
permitted with zero target evaluations recorded; they consume container time. Post-start raw public JAX callables require proper evaluation logging.
No private simulator imports. The API's generic checkpoint wording does not
license excluding work from the competition clock or claiming exact native
resume. [Current Objective API](https://raw.githubusercontent.com/artificial-scientist-lab/Learn2Design-2026/main/docs/dfbench/Objective-API-Reference.md).

## First choose the submission strategy

Aim for top3, with top10 the minimum performance target. The deliverable must be
an attributed own contribution improving the strong public recipe at4h across
new topology groups. No present evidence supports a rank probability. The public
recipe is associated with Round1 rank4; its bytes were not authenticated against
the ranked ZIP. Beating submission48 alone is insufficient.

Keep native donor retrieval,1024-start screening,16 chains, forecast selection,
two demes, restart schedule and LR decay as the comparator. EXP096 supports decay;
EXP097/098 and101/105 reject the tested selection/geometry replacements under
their frozen gates. Their failures remain failures. A broad portfolio of nearby
tweaks would spend the remaining confirmation window on selection noise.

The selected next hypothesis is **Adam correction age since the existing moment
clear, separately for each chain**. This is a small adaptation of established
optimizer principles to the public optical recipe. Its implementation, tests,
event-level measurements and any demonstrated incremental4h gain would be ours.
Credit the public recipe, Kingma/Ba and Ellis etal. Preserve license notices and
the exact public source/compatibility patch lineage in a prospective artifact.
Do not claim a learned optimizer, PINN, new Adam mathematics, or a positive result.

Inspected source: `run_data/exp092/reference/rank4_compatible.py`,SHA256
`54feb6fd8c3227ac9cd36fa03493ba147f219163fb17cfeea929e29670c942f3`.
Check this identity against the frozen asset manifest before implementation;
the proposal is defined by its actual update/reset sites, not a filename alone.
Around lines1052–1061 the moment updates use global `step` for correction.
Selection clears all moments under the native setting; donor kicks clear the
`kick_idx` slots. NaN rescue changes points while retaining moments.

For native betas(.9,.99), an old global clock and constant nonzero gradient after
a clear, ignoring epsilon, native update magnitude divided by LR is
`R(k)=(1−.9^k)/sqrt(1−.99^k)`. Local correction gives1 in this example.
CPU calculation found `R(1)=1`, `R(13)=2.1310783494`, `R(100)=1.2558995728`.
Thus the hypothesis concerns a short transient after reset, not an exploding
first step. This algebra establishes different updates, not superior loss.
The transient may be beneficial basin exploration; removing it may lose.

Prospective implementation contract:

- Initialize one integer age per slot; increment for every moment recurrence,
  then use that age in both bias-correction denominators.
- Clear age exactly where native clears both moments. At native selection this
  includes unchanged survivors. At kicks use the exact moment-clear mask even
  if fewer donor injections succeed. Repeated same-step clears are idempotent.
- NaN rescue does not clear age. Preserve global step for schedules, RNG and LR;
  preserve every other default and all original reset decisions.
- Compare uninterrupted runs. No checkpoint resume is claimed. A resumed variant
  would need serialized ages plus all other state and separate continuation tests.
- Log event masks, pre/post ages, update norms, finite gradients, feasibility and
  costs symmetrically in both arms, with bounded overhead. Keep scientific code
  in `lab/`, not historical experiment directories; no implementation yet.

## Why this takes priority tonight

It has a source-confirmed mechanism, no training corpus requirement, one changed
factor, cheap CPU falsification and a decisive full-horizon comparison. It also
can fail cleanly. The evidence does not justify promoting it over untested
alternatives on expected score; this is a deadline-sensitive experiment choice.

Next research after the delivery window should proceed in this order:

1. Complete-state continuation parity, then common-state action forks measured
   at several remaining horizons. Ask whether available actions beat continuation
   often enough to supply an oracle advantage. Keep topology-disjoint validation.
2. Audit existing surrogate selection utility on retained screen distributions
   before training a generator. Cheap inference must compensate for missed good
   starts and match the full native baseline, not merely uniform64 proposals.
3. Only after those gates, learn finite-horizon allocation or proposal rules.
   Keep feasible final loss authoritative and include inference/training costs.

If tonight's candidate fails, report no eligible new contribution for Friday.
The protected panel is not a development rescue set, and unmodified public code
does not become our contribution. Submission48 remains unchanged. The concrete
[overnight plan](2026-09-09-overnight-plan.md) implements this strategy and makes
the confirmation-calendar tradeoff explicit.
