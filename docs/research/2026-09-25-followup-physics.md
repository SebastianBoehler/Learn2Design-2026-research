# Optical physics audit of NEXT-WAVE-001

September 25, 2026. Independent physics perspective on retained A100 development
data. No cluster action, simulator call, submission change, or frozen campaign edit.
This note reads [the current status](../../STATUS.md),
[contracts](../scoring.md), [research guide](../agents/research-approach.md),
[frozen protocol](../../lab/next_wave/preregistration.md),
[deployment](../../run_data/next-wave/deployment.json), source-specific
[arm receipts](../../run_data/next-wave/retention-arm-5.json), and the retained
`run_data/next-wave/retained-20260925/{pilots,arms}/` raw `result.json`,
`curve.json`, `aux-*.npz`, and `r-*.npz` files. The receipt link is an example;
the six `retention-arm-*.json` receipts and three pilot receipts cover every
arm. Frozen raw JSON and its hashes remain authoritative over these derived
calculations.

## Decision

R provides a real mechanism observation: physically feasible near-edge
reflectivity edits can preserve, and sometimes slightly improve, a parent's
scalar response. It does **not** establish that routing simplification caused
its four-hour endpoint advantage. C, L, R and the contemporary P/U observations
do not beat the strongest complete reference on their matched cases. A future
power-constraint method is now motivated by measured headroom, especially the
detector constraint on 425, but its benefit remains untested. Do not promote a
method, infer a hidden-ten-topology mean, or claim H100 transfer from this panel.

## Matched endpoints and exact mechanism

Every new full arm reached 14,400 scored Objective seconds and its raw directory
passed the source-bound retention validator. Best feasible loss is the score;
lower is better. Each row is one reused topology, one A100 run.

| Case | New method, job | Four-hour loss | Strongest retained complete control | Difference from control |
|---|---|---:|---:|---:|
| 426 | C update cooling, 2915327 | .405152 | N .159484 | +.245668 |
| 426 | P contemporary, 2915328 | .375429 | N .159484 | +.215945 |
| 426 | U contemporary, 2915329 | .277578 | N .159484 | +.118094 |
| 425 | C update cooling, 2915333 | .174532 | U −.032796 | +.207328 |
| 425 | L Lookahead, 2915334 | .410890 | U −.032796 | +.443686 |
| 425 | R routing, 2915335 | .181265 | U −.032796 | +.214061 |

The retained N425 value is .185342: C and R beat it by only .010810 and
.004077, respectively, with no contemporary N425 repeat. Earlier 426 P
.154376 became .405114 on an identical-seed rerun and .375429 here; U's
older .404380 became .277578 here. Those spreads exceed the small N425
advantages. The equal 423/425/426 earlier panel also favored U mean .055025
over P .155080, M .089729, T .345452 and N .233836; S lacks 423. See
[the overnight raw review](2026-09-25-overnight-wave-results.md). This is a
whole-policy and runtime comparison, not a controlled physical ablation.

The three 2,400-second mechanics pilots finished C426 .427654, L425 .788886,
and R425 .635931. The R pilot reached its first episode and installed four
feasible children. These pilot endpoints do not test four-hour performance.

## What the paired physical arrays say

`aux_capture` retains already returned `x`, loss, gradient, sensitivity loss,
penalty, feasibility, per-group powers and signed headroom at the first and
every hundredth gradient call and at each feasible best improvement. It adds
zero simulator evaluations. Headroom is exactly `1 − power / threshold`; the
worst utilization below is the maximum ratio over all elements and groups.
The winning state in each arm is present because improvements trigger capture.

| Arm | Winning time, scored s | Hard utilization | Soft utilization | Detector utilization | Feasible sampled rows |
|---|---:|---:|---:|---:|---:|
| C426 | 14,001 | .999353 | .651522 | .915457 | 1,670/1,976 |
| P426 | 7,954 | .978551 | .973988 | .578928 | 1,609/1,936 |
| U426 | 14,383 | .992100 | .125990 | .662512 | 2,027/2,408 |
| C425 | 14,142 | .992940 | .517621 | .890992 | 2,048/2,488 |
| L425 | 13,475 | .999123 | .995794 | .077973 | 1,862/2,440 |
| R425 | 14,311 | .999180 | .977934 | .998851 | 2,144/2,616 |

Every captured winning state has `penalty=0` and loss equal to
`sensitivity_loss`. Thus its feasibility is measured rather than inferred
from coordinate bounds. Several winners sit within roughly 0.1–0.8% of the
hard-power limit; R425 also sits within 0.12% of the detector limit. This
makes boundary-aware directions plausible. It does not prove that a power
constraint blocked a better nearby sensitivity value, or that reducing source
power would improve loss.

Among sampled infeasible rows, each had a measured group-power exceedance.
For 426 C/P/U, hard-power exceedances number 183/168/224 and detector
exceedances 91/153/154. For 425 C/L/R, hard exceedances are 120/92/53 and
detector exceedances 327/469/398. Some rows exceed multiple groups. In this
sample, detector violations dominate 425 infeasibility, yet hard power is the
tightest winner constraint for all three 425 methods. The different sets of
captured rows depend on method trajectory and event-triggered capture; these
fractions are **not** comparable unbiased violation rates or causal effects.

The geometry is physically coupled: a reflectivity move may redirect carrier
power, alter cavity response and change readout noise while remaining inside
all parameter boxes. A low-dimensional chart of scalar loss cannot reveal the
actual optical field or frequency response. The public Objective exposes
grouped powers and scalar sensitivity, not field operators or per-frequency
noise decomposition. The measured margins should guide a constrained test,
not a narrative that the hard limit is universally active.

## R425 routing intervention, measured versus inferred

R starts with native 16-chain search, then at 1,800/3,600/5,400/7,200 scored
seconds probes each of four best feasible archived parents at physical
reflectivity edges. The parent is rescored; only actually feasible children
within .002 loss and +.01 worst-utilization tolerances qualify. Each accepted
child occupies a weak chain, with 300 s coordinate freeze and 600 s
replacement protection. The exact source-bound validator checks probe calls,
power ratios, installation, freeze and release. See
[`routing_operator.py`](../../lab/next_wave/routing_operator.py) and
[`routing_audit.py`](../../lab/next_wave/routing_audit.py).

Across four episodes R proposed 272 eligible points; 215 were feasible,
including the 16 re-evaluated parents. All 16 selected children were feasible
and had immediate losses below their own parents by between about
`4.8e−10` and `.004482`; the median decrease was `.000117`, and the sum of
these 16 parent-child changes was `.011227`. The largest selected child
utilization increase was .008858, within the preregistered .01 rule. R charged
71.82 scored seconds for all routing episodes, far below its 1,440 s cap.
The pilot separately accepted four children in its single episode and charged
13.92 s. These counts establish action legality and local response; they do
not show continuation value per child.

The best R425 state appeared at 14,311 s, long after all routing releases and
the 11,520 s native selection event. Its captured batch row maps to chain
slot 10 under the two eight-row gradient calls. That slot received a new
lineage at the later native selection. Its post-selection vector is nearest
the pre-selection slot 14 vector, whose lineage came from a routing child at
5,400 s, but the native selection may use crossover and perturbation. The
retained event does not assign an unambiguous parent or counterfactual. It is
physically plausible that routed material contributed; the raw does not prove
it, nor that the 300 s freeze helped. The selected near-edge value is not
literal hardware removal, and reduced effective degrees of freedom did not
reduce the simulator's full optical evaluation cost.

The only four-hour endpoint comparison is R .181265 versus historical N425
.185342, while historical U425 is −.032796 and S425 .000662. R's observed
advantage over N is smaller than known P/U same-case run spread on 426; without
a contemporary matched N and a no-freeze or no-routing ablation, do not assign
the .004077 delta to the physical intervention. A useful next result would be
repeated, endpoint-relevant child descendants that beat both N and U under
equal charged budgets. Failure would be feasible near-edge children that never
survive to improve the full-budget archive.

## Literature checked and implications

- **Krenn, Drori and Adhikari, [Digital Discovery of interferometric
  Gravitational Wave Detectors, arXiv:2312.04258v1 main text and simplification
  appendix](https://arxiv.org/html/2312.04258v1)**. The authors combine a
  population of local searches with explicit simplification; their physical
  simplification tests edge transmission and later reoptimizes. R borrows the
  testable near-edge intervention, but its 16 chains, fixed topology,
  no field-based substitutions and four-hour GPU budget differ profoundly
  from Urania. The paper's penalty and power values are not the dfbench
  contract: use the public Objective thresholds. Predicted raw signature here:
  feasible edge edits with preserved sensitivity, followed by better released
  descendants. Competing explanation: ordinary native selection or random
  perturbation produces the descendant gain. R verifies the first part, not
  the second causally.
- **Kimble, Levin, Matsko, Thorne and Vyatchanin,
  [gr-qc/0008026v2, sections IV.2–IV.4](https://arxiv.org/html/gr-qc/0008026v2)**.
  The input squeeze angle and optomechanical coupling are frequency dependent;
  an angle optimized at one frequency can narrow the useful band or worsen
  noise outside it. This is a reason not to infer that globally maximizing
  squeezing or power improves our broadband scalar. Predicted signature for a
  distinct, legal power/angle proposal: actual sensitivity improvement across
  the Objective's full target, with feasibility preserved. Competing
  explanation: a scalar win due to other topology coordinates or a boundary
  event. The current aux has no spectral decomposition to arbitrate those
  stories. This paper's idealized interferometer is physical motivation,
  not a derivation of this UIFO's optimum.

## Future-only capture and decision

The new telemetry answers whether each sampled state and every new incumbent
is power-feasible, which group is close to its limit, and whether R's probes
and freeze/release physically occurred. It cannot reconstruct every optimizer
transition, estimate a power Jacobian, map per-frequency sensitivity, or prove
selection ancestry. A narrow future addition is a buffered per-gradient-wave
record of slot/lineage, loss/feasibility, worst utilization plus group and
element index, and objective/host capture time; keep full arrays at current
cadence and every improvement. At native selection, record the exact source
slot or crossover parents for each replaced slot. This uses already returned
aux and avoids additional simulator calls or massive duplicate arrays.

For a new headroom method, preregister a charged local finite-difference
constraint model only on feasible parents whose measured utilization is near
one. The expected mechanism is an actually feasible sensitivity improvement
with constraint prediction calibrated by its scored probes. A few active
groups or useful local directions would justify a full four-hour matched
arm; inaccurate Jacobians, repeated feasibility failures, or no continued
archive gain would deprioritize it. Compare the **whole** method with the
strongest complete controls and submission 213. Keep 427/428 untouched until
a candidate is frozen. All current evidence is A100 development evidence;
the official score uses ten unseen topologies on H100.
