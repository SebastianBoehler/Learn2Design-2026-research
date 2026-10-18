# What we learned, and what to do before Round 3

September 28, 2026. This review combines independent method-history,
raw-trajectory and execution-system reviews after cleanup and completed night
retention. The user prioritized a chance of submission improvement over broader
evidence. New campaign choices below are prepared, not launched.

## The problem in ordinary language

The topology is the fixed wiring of an optical detector. We adjust roughly 200
continuous settings to make it sensitive while respecting actual optical power
constraints. Each topology is a different search problem. A random seed creates
another search on the same topology; it does not create a new outer example.

The algorithm gets four scored hours. Its score is the best feasible design
it evaluated during that time, even if its current design later becomes worse.
The competition averages ten such endpoint scores. Lower is better, and negative
values are legitimate. Saving an old best protects the recorded score; it cannot
recover the future discoveries of a trajectory whose time was diverted.

Our strong recipe first uses public optimized designs to propose starting
points, evaluates 1,024, and admits 16 diverse trajectories. Adam improves these
in parallel, with donor restarts, population selection and decreasing step size.
Native N and submitted S differ in how they count Adam's correction age after
clearing its memory. S mixes the two age conventions across its slots. Neither
is a static random-search baseline. The whole search rule is the submission.

## What changed our understanding

The strongest historical progress came from adopting the **complete attributed
donor-initialized native recipe**, not from a collection of tiny local proposal
gains. Six old four-hour pairs improved the mean from 1.358453 for submission 48
to .275398 for native. Mixed correction ages then helped on two development
pairs, but later native-versus-S results change sign across panels. S213 is the
incumbent, not a demonstrated universally stronger control.

Archive resets improved a ten-case 20-minute study. Their useful lesson is that
point location and optimizer memory are separate choices; that short study does
not establish their four-hour effect. Recent full-budget CMA, projected search,
DE and donor/acquisition policies supply real negative evidence about their
complete implementations. Cleanup does not remove those losses. EXP121 C is
different: its longest retained run was 45 minutes, with near-ties against R/U.
Its four-hour performance is genuinely unmeasured.

The [method review](2026-09-28-method-evidence-review.md) gives exact source
receipts, horizons, comparator identities and recoverable H/Sunday endpoints.
The original validator failures remain part of those records.

## What the completed night actually shows

All twelve four-hour endpoints validated. Equal-case means were S .123748,
P .188206 and Q .246278. P−S is +.064457 and Q−S +.122529. Both stress and
filtered-fresh subgroup means lose. The two outcome-selected stress cases and
two fresh cases restricted to 1–8 powers, each with one optimizer seed, do not
estimate the hidden score.

The trajectory detail changes the diagnosis. On N2, P was better at two hours
(.149029 versus S .199693), but S won after four (−.060111 versus −.030061).
At three hours S had already crossed below zero while Q remained .229608.
Late improvement is real; an intermediate ranking cannot substitute for the
endpoint. Matched seeds and starts did not keep trajectories equal before probes.

The [raw mechanism profile](2026-09-28-night-mechanism-profile.md) separates
activation, finite-difference samples, trial acceptance, derivative compilation
and later progress. Its figures come from retained raw. They are not invented
landscape projections. The record supports a particular step-scale and reuse
problem, not a proven general cause of endpoint loss.

## Where the bottleneck appears to be

**Measured:** local feasible improvements occur, but the tested complete
policies often lose. Probe allowances were not exhausted and no night probe child entered
the live population. Q pays a substantial one-time derivative setup cost and
retries rejected large radii; P's model samples can be useful independently of
its predicted step. Feasible archive gains and continued trajectory gains must
be counted separately.

**Hypothesis:** useful directions may need a smaller initial scale, preserved
local state and enough continuation to earn their cost. That hypothesis requires
a changed, controlled policy. Sunday already tried live insertion and still
lost; “insert children” by itself is not the missing explanation.

**Unknown:** how much endpoint variation comes from allocation timing, changed
random-event order, numerical differences or missed late escapes. One seed per
case cannot separate them. Similar total evaluation counts do not establish
equal sequences or counterfactual outcomes. More logging alone cannot provide
the outcome of an action we did not take.

For dynamic learning, the useful future training example is a retained state
with competing, charged continuations and their later returns. The donor corpus
contains selected endpoint designs, not those action values. A learned router
from a handful of observed winners is not a credible deadline shortcut.

## What cleanup permits now

| Before: inherited campaign boundary | Now: choose it for the actual experiment |
|---|---|
| General contexts often inherited a 1–8 source-power filter | Source count is descriptive; legal broader contexts are admitted |
| New ideas often fit inside S's fixed population and hooks | A factory can own initialization, coordinates, optimizer, population and stopping |
| Short gates and worst-case harm could become permanent bans | Judge a policy at its measured horizon; keep mean primary and risk visible |
| Diagnostics/finalization failures could obscure endpoints | Retain scientific traces, execution state and diagnostics separately |
| A100-specific validators stood in for deployment validity | Research comparability and H100 qualification are separate checks |

Five public contexts were constructed locally with zero Objective evaluations;
the chosen first three have 6, 9 and 9 source-power coordinates. The latter two
would have been excluded by the old night sampler. They were not selected for
those counts. This shows expanded experimental coverage, not a performance gain.

The [runtime review](2026-09-28-experiment-readiness.md) also finds limits:
the generic runner is in-process and its checkpoint directory alone does not
provide durable periodic evidence or a hard deadline. The focused campaign
adapter addresses retention while leaving historical workers unchanged. Local
checks do not qualify four hours on A100 or deployment on H100.

## The next decision

Use three lanes for fifteen full runs: S/N on three unfiltered contexts,
C/R/U on two of them, then S/N plus the selected allocation policy on the first
context with a second optimizer seed. R/C/U all spend 1,536 initialization
evaluations, separating equal work from selection of promising starts. Select
the final allocation challenger only after both full C/R/U panels finish.
This adapts the experiment sequence, not the submitted algorithm mid-run.

This uses **60 scored A100 GPU-hours**, at most **70 allocated hours 5 minutes** including
infrastructure, mechanics and setup/finalization headroom. Noon Monday through Tuesday 10:30 is
the capacity plan, subject to approval and queueing. Candidate/S/N H100 transfer
needs a separately approved maximum **28.5 allocation-hours**, fewer if N is
the only challenger. No fourth concurrent lane is assumed.

The [exact campaign and backward schedule](2026-09-28-deadline-campaign.md)
specify cases, comparisons, decision rules, queue cutoffs and Wednesday's upload
approval window. The [machine-readable plan](evidence/2026-09-28-deadline-plan.json)
is a proposal, not a job ledger. Round 3 ends Wednesday **September 30, 13:59
Berlin**; target any approved upload by 10:00. No cloud launch, Codabench change,
commit or push occurred in this review.

## Delivered and verified

- [Visual review](../explainer/concept-lab/review-20260928/index.html): actual cutoff data,
  complete curves, paired endpoint graphics, mechanism costs and the schedule.
  Local browser checks confirmed all three figures load, two-/four-hour N2
  ordering, no console errors and no body overflow at narrow width.
- [Living paper](../../technical_report/main.pdf): updated and compiled with
  `latexmk`, four pages, no compilation warnings or overflowing boxes. The
  earlier architecture sections remain in the source tree and detailed history
  remains in the linked method review.
- [Frozen offline proposal](../../run_data/deadline-panel/proposed-20260928-1000/proposal.json):
  48 captured members verified against current source, isolated imports passed,
  20 static shell scripts checked; W remains unrendered until the six-result
  barrier. Submission 213's ZIP hash remains unchanged.
- Repository audit equivalents: 1,700 tests passed on the full run; its one
  failing report-length test identified the initial six-page draft. After
  condensing to four pages, that test passed on a targeted rerun. Artifact,
  doctor, current-campaign audit, compilation and diff whitespace checks passed.
  The final campaign-specific suite independently passed 39 tests.

Runtime capacity, the recorded remote Python path, A100 mechanics and H100
qualification remain unverified. No local check is represented as a live GPU run.
