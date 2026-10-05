# Self-imposed constraints: audit and effects

September 28, 2026. Audit/report only, as requested. No optimizer, validator,
sampling policy, frozen campaign, submission or cloud resource was changed.

## Scope and interpretation

Repository-wide filename/text searches covered the research harness, tests,
current guidance, upstream scaffold and selected historical gate records.
A read-only AST inventory parsed 999 Python files in `lab`, 19 in `learn2design`,
7 in `research_artifact/tools` and 7 in `technical_report/scripts`, without syntax
errors. It found 6,816 assert/raise nodes in `lab` (including tests). That count
is an inventory, not a claim that every assertion received individual review.
The restrictions below were inspected in their implementations and relevant
callers. Historical `.weco` records were searched for inherited wording, not
rewritten or exhaustively revalidated. This is a confirmed findings list, not a
proof that no other restriction exists anywhere in the repository.

Official sources checked during this audit:
[submission](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/submission.md),
[scoring](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/scoring.md),
[benchmark](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/dfbench_overview.md),
[Objective API](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/dfbench/Objective-API-Reference.md).

An algorithm needs finite choices. A step size or population size is not itself
a bug. The problem is treating a campaign choice, unsupported implementation
mode or research gate as a universal eligibility rule. Keep preregistered
choices when interpreting old results; choose new ones explicitly for future work.

## Topologies and evidence coverage

| ID | Restriction and location | Effect | Scope / proposed treatment |
|---|---|---|---|
| T1 | `followup_wave/power_operator.py:context` requires 1–8 source-power coordinates; `night_refine/sampling.py` and `fresh_panel/preparation.py` repeat that filter | Excludes valid higher-power-count contexts; conditions our evidence on a narrower source/squeezer composition. The shared context also restricts overnight S and Q, although Q uses a full-vector model | Unsupported universal cap. Separate method applicability from topology eligibility in future code |
| T2 | `public_panel/context.py:corpus_probe` raises on exact donor-topology overlap; several workers/validators require `corpus_overlap=False` | Prevents measuring these policies on corpus-overlapping public cases and excludes exact-match donor opportunities from those panels | Useful unseen-case research condition, not a competition ban. Label/stratify overlap rather than require it universally |
| T3 | `night_refine/sampling.py` excludes historical seeds, exact topology strings and base hashes | Limits sampling to unseen contexts and prevents repeats through this sampler. Exact-string novelty does not prove graph dissimilarity or representativeness | Explicit sampling choice. Repeats remain useful for variance; do not count them as new topologies |
| T4 | Overnight C2/C3 are selected stress cases; only N1/N2 are fresh in the executed design | Half the four-case mean reflects outcome-selected cases. Each case has 25% weight; only two fresh cases inform fresh generalization | Evidence limitation, not a scoring error. Keep stress and fresh means separate; do not retrospectively change weights |
| T5 | Fixed seed/method matrices, reserved 428 and other historical reserved seeds | Limits each authorized campaign's coverage and replications; does not describe a competition seed restriction | Preserve current authorization. A future approved design may allocate cases differently |

T1 has an observed consequence: `lab/night_refine/bases.json` records five
preparation candidates, including rejected seed 143798382 with ten powers.
Accepted N1/N2 have six/seven powers; unused N3/N4 have five/four. This is not an
estimate of the rejection rate in the hidden distribution. No scoring was needed
to reject that context.

The cap is not explained by the eight-row evaluator: `PowerProfiles._score`
chunks and pads arbitrary-length lists. Eight powers require 17 model points;
ten require 21. Both use three eight-row calls. This removes a supposed batching
justification; it does not prove identical runtime or numerical behavior.

## Which algorithms our experiment wrappers admit

| ID | Restriction and location | Effect | Scope / proposed treatment |
|---|---|---|---|
| A1 | `sunday_power/algorithm.py`, inherited by `night_refine/algorithm.py`, requires S's 16 chains, batch 8, screen 1,024, two demes and other exact settings | The wrapper compares modifications of S, not arbitrary complete policies. Different population/admission/search architectures fail its configuration checks | Keep for S-preserving experiments; do not reuse as a general method contract |
| A2 | Same wrappers require default penalty, disable reparameterization/noise/polish/evolutionary fraction/EMA/crossover, and reject external initial parameters/resume | Legal alternative coordinates, penalties, initializers and optimization components cannot pass unchanged through these wrappers | These are baseline-preservation choices. Same starts are needed for some causal questions, not every whole-policy comparison |
| A3 | `parallel_context.prepare` requires float64 and sets unbounded space; power methods assume sigmoid/logit coordinates | Restricts precision and coordinate representation; can obscure opportunities for other numerically validated representations | Engineering assumptions. Do not remove numerical checks without replacing their guarantees; never impose them as official API restrictions |
| A4 | `telemetry/native.py:record_native` explicitly rejects reparam, ES, EMA, crossover, polish and resume modes | Instrumentation compatibility can block an algorithm even when the algorithm itself is legal | Extend or replace the observer for that method; do not choose methods solely to satisfy this recorder |
| A5 | P/H power proposals change only source powers; other coordinates remain fixed during that local move | Cannot exploit simultaneous changes in power, phase, geometry or squeezing in that operator | Deliberate subspace experiment. Native S still adjusts all coordinates, and Q already uses the full vector |
| A6 | `night_refine/policy.py` gives P 100 seconds and Q 240 seconds; triggers at 3,600/7,200/10,800/12,960/13,968 seconds | P/Q receive at most about 0.69%/1.67% of the four-hour budget, with no regular probe before one hour | Tests a small addition to S, not the best possible allocation to either method. These are charged-time allowances, not guaranteed spending |
| A7 | Overnight probes require a feasible global-best parent with maximum power utilization at least 0.9 | Ignores less-saturated parents and alternate basins; cannot explore through an infeasible parent using this branch | Mechanism choice. Physical feasibility is required for the final score, not for every intermediate search point |
| A8 | Overnight probes may never change native x/m/v/ages/archives; Sunday insertion is limited to native replacement opportunities and same-deme choices | Overnight improvements do not seed subsequent native refinement. Sunday improvements have restricted opportunities to do so | Intentional tests of different coupling policies, not proof that active insertion or dynamic scheduling is forbidden |
| A9 | `followup_wave/power_operator.py` uses finite difference 0.001, radius 0.02 and gain thresholds; `power_profiles.py` tries step factors 1 and 0.5 | Restricts the local search to small moves and two trial scales; can miss improvements outside that neighborhood | Tunable algorithm design, not physics or eligibility limits |
| A10 | `night_refine/geometry.py` uses four active constraints, at most four steps, bounded radii and 80% of modeled slack; `coupled.py` requires derivative sanity and gain-ratio acceptance | Limits Q's local model, depth and willingness to continue; prediction checks consume part of its small allowance | Keep actual feasibility checks. Model size, margins and acceptance policy are design choices, not official constraints |
| A11 | `corpus_bounds.py` accepts only up to 2e-12 normalized donor-bound excess; canonical donor coverage is required by `corpus_probe` | Rejects donors needing larger repairs and requires a particular donor-index implementation for those campaigns | Protects audited transfer semantics; alternative repair/retrieval/initialization methods need their own validation, not this inherited gate |

A8/A10 govern internal continuation and branch acceptance. They do **not** erase
a timely feasible Objective sample from the final minimum merely because a local
operator rejects it. Likewise, an infeasible sample may be evaluated; it simply
cannot be the official feasible endpoint.

## Which results and methods our gates accept

| ID | Restriction and location | Effect | Scope / proposed treatment |
|---|---|---|---|
| G1 | Historical mean-improvement floors, win counts, worst-harm limits, leave-one-out wins and repeat-stability gates in `reset_age/analysis.py`, `probe_allocation/gates.py`, `refinement_clock/gates.py` and others | Can reject a method that improves the arithmetic mean on the tested panel, especially one with concentrated gains | Report these as risk/advancement policies separately from the official target; no universal extra veto |
| G2 | Historical relative-score gates in `reset_age/submission_validation.py` and `submission_admission.py` require positive comparator scores and ratios such as ≤0.80 | Cannot represent comparisons with zero/negative reference scores cleanly and demands a fixed relative improvement | Valid only for their original positive-score cases. Use signed differences for broader comparisons |
| G3 | EXP-076 uses 270-second losses to select/stop a family; EXP-075 uses 600-second gates; EXP-121 uses a 2,700-second performance screen before its branch choice | Can prevent slow-starting methods reaching a full-budget trial; cannot establish their four-hour inferiority | Historical outcomes stay recorded. Current guidance already limits their interpretation to the measured horizon |
| G4 | Historical minimum throughput ratios (e.g. 1.8), overhead ratios and repeat-spread limits | Can discard fewer-but-better-evaluation strategies, costly initialization, or variable methods despite potentially better final mean | Useful cost diagnostics; they are not substitutes for full-budget endpoint evidence |
| G5 | `public_panel/evidence.py` requires more than 1,024 evaluations; `donor_structure/analysis.py` also checks this | Rejects sparse-call policies, including possible surrogate-heavy policies with few real evaluations | Specific continuous-search completion checks, unsuitable as general legal-result checks |
| G6 | `night_refine/validate.py` and several other validators require runtime through the full horizon and a final curve sample in the last 30 seconds | Could reject an early-finishing valid method or one doing a long last computation without a final admitted call | Distinguish completion of a registered continuous run from validity of an official endpoint; the best can occur much earlier |
| G7 | `public_panel/evidence.py:runtime_gate` requires exactly one float64 A100-PCIE-40GB and fixed package/evaluator identities | Rejects another runtime, including an H100, if reused unchanged; our smaller local allocation limits feasible batch/memory/CPU designs | Correct for comparability of that campaign. A separate official-hardware qualification must use the official allocation |
| G8 | Sunday's recomputation uses exact array equality in `sunday_power/validation.py` | 1–2 ULP reconstruction discrepancies left two complete Sunday outcomes provisional locally | Preserve raw hashes and original verdicts. Future numerical recomputation needs justified tolerances; night already has an 8-epsilon reconstruction check |
| G9 | Campaign validity also requires auxiliary files, mechanism checks, phase-log success and successful finalization | A scientific curve can exist while the research run fails its richer contract; validators/serialization can stop dependent jobs | Report scientific outcome, mechanics, artifact integrity and allocation state separately. Missing provenance still must not be silently waived |
| G10 | No-feasible outcomes are generally rejected or left incomplete rather than assigned the organizer's random-search replacement | Our general harness is not an exact replica of official aggregate scoring in this case | Reporting gap. Retain the case and state the missing official baseline; never drop it or invent a replacement value |
| G11 | `night_refine/analysis.py` unconditionally emits `keep submission213; no automatic promotion` | A status sentence could be mistaken for a data-derived scientific verdict even if future completed means favored a challenger | Keep no-auto-upload authority, but separate it from evidence-based comparison and recommendation |

Illustrative check using the existing EXP-121 gate: paired deltas `[-0.4, +0.2]`
have mean `-0.1` (lower is better), but `passed(deltas, -0.02)` returns false
because worst harm exceeds 0.10. These are illustrative numbers, not new results.

G8/G9 already have observed consequences in the retained Sunday/FRESH-PANEL/H
records. They do not prove those candidates would win: the provisional Sunday
mean still loses. G10 did not affect the eight night endpoints checked in the
[comparison audit](2026-09-28-night-comparison-audit.md); each had feasible samples.

## Previously corrected guidance and checks to retain

- Historical instructions requiring instance-independent preclock work were
  narrower than the official public-context initialization permission. Current
  AGENTS/research guidance already corrects this; old `.weco` prose is history.
- The current guide already says batch/population sizes and harm gates are our
  choices, and short screens cannot reject full-budget families. The remaining
  problem is enforcing that distinction at reused code boundaries.
- A 3×3 competition topology and the supplied topology's fixed connectivity are
  official scope, not accidental exclusions. Broader source counts remain
  within 3×3. We are not authorized to change a supplied topology during a run.
- Preserve the Objective lifecycle, physical feasibility, original scored
  budget, container/resource constraints, provenance, attribution and no-private-
  topology/no-simulator-bypass requirements.
- Preserve exact IDs, launch authority, immutable source/raw and accounting.
  These protect the user's resources and evidence; relaxing them would not
  enlarge the legal algorithmic design space.
- Equality of hashes and unchanged retained bytes is different from equality
  of independently recomputed floating-point expressions. Do not loosen both.
- Supporting arbitrary official inputs does not mean taking every experimental
  knob to infinity. Resource-aware finite choices and meaningful verification
  remain necessary.

## Proposed fix order, pending the user's selection

1. Separate public context validation from power-operator applicability; remove
   the inherited 1–8 eligibility cap for future general-purpose methods/sampling.
2. Separate official endpoint extraction from campaign mechanics, telemetry,
   continuous-run completion and advancement verdicts; expose each outcome.
3. Separate sampling strata from legality: fresh/seen, donor overlap, stress
   selection and source count should be explicit in evidence claims.
4. Introduce method-appropriate wrappers/recorders when testing a different
   architecture; retain exact S wrappers for questions that intentionally fix S.
5. Keep score deltas primary, risk diagnostics explicit and historical gate
   outcomes scoped. Separate scientific recommendations from upload authority.
6. Qualify deployment on official resources before claiming hardware transfer.

Read-only validation of the active night source and archive passed during this
audit. No new optimization, GPU job, score, fix or automatic promotion occurred.
The restrictions explain limits of our exploration and evidence, not the cause
of every observed loss. Their removal is not evidence of a future performance win.
