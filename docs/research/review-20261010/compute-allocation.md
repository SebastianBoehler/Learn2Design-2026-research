# Compute allocation — October 10, 2026

Mateo Silva is a fictional engineering-economics review persona. Independent
review first; no new persona report was read before these conclusions.
The historical one-GPU limit and deadline do not govern this review. The human
has removed the four-lane assumption. The root supplied a live capacity receipt;
this reviewer performed no cloud action or Objective evaluation.

**Decision-changing check:** can each source-qualified, paired experiment finish
its full 14,400-second horizon, validation and retention by the intended review?
Permission, static validity, queue acceptance, actual start and valid result are
different states. My strongest objection is allocating from free-GPU counts
while ignoring CPU fit, planned backfill, qualification and supervisor lifetime.

## Current capacity: an observed opportunity, not a reservation

Root observation: **October 10, 08:29:57 CEST**, exact
`mlcloud-galvani / galvani / gfh527 / gehler / a100-galvani / normal`.
Receipt: [capacity snapshot](../../../.journal/day-review-20261010/capacity/snapshot-20261010T062957354819Z.json).
The [corrected interpretation](../../../.journal/day-review-20261010/capacity/interpretation.json)
excludes reserved, drained and down nodes. Dated descriptors show:

- Normal QOS: 36 GPUs per user, 36 running jobs, 300 submitted jobs; 72-hour wall limit.
- Association: 500 running jobs and 2,500 submissions; normal QOS is tighter.
- Four own long workers RUNNING, zero own pending jobs, no own start estimates.
- 201 configured partition GPUs, 104 allocated, 32 apparently unallocated on
  nodes without reserved/drain/down state; fair-share value 0.378606.
- 95 pending partition jobs: 50 constrained by QOS, 23 held, 14 dependencies,
  four priority, one resources, three other reasons. These reasons can change.

For the proven research request of **one GPU, two CPUs, 32 GiB**, descriptor
arithmetic reduces 32 to **29** joint fits: two GPUs belong to excluded cn213;
one cn220 GPU has no available CPU. Of those 29, **19** are on nodes marked
`MIXED+PLANNED`; ten are unplanned joint fits. Slurm can reserve future backfill
and other users can take resources. Neither 29 nor ten is a start guarantee.

The CPU supervisor also consumes a normal running-job slot. With four existing
workers and one supervisor, QOS permits at most **31 additional one-job GPU
workers**, before qualification jobs. After the old jobs finish, one supervisor
leaves at most 35 science jobs. GPU and running-job limits must both pass.
Actual resource admission remains Slurm's decision; use normal priority.

## What the completed campaign actually cost

Independent reconstruction reads and hash-checks all 88 four-hour raw results
through the handoff receipts. Dated cutoff: **08:18 CEST**.
[Derived analysis](../../../.journal/day-review-20261010/mateo/allocation-analysis.json)
retains result hashes, exact jobs, seeds, curves' best times and allocation rows.

| Work | Scored GPU-hours | Actual allocated GPU-hours |
|---|---:|---:|
| 88 validated scientific endpoints | 352 | 359.3511 |
| Three separate full run-local package validators | outside paired science | 12.2375 |
| CUDA gate 2952571 | no Objective calls | 0.0025 |
| Fourteen failed original workers | no valid endpoint | 0.7333 |
| Four running long workers, if eventually valid | 40 at their 8/12-hour horizons | not terminal yet |

Mean allocated overhead above four hours was 300.73 seconds; median 298.5,
maximum 373. Raw-runner overhead alone averaged 245.76 seconds. Queue residence
is outside GPU allocation but delays the decision and consumes a running CPU
supervisor's lifetime. The three package validators each occupied about four
hours; that historical choice is not an official qualification requirement.

Use **255 minutes** per future four-hour stage as a planning service envelope,
plus **30 minutes** for final retrieval, checks and review preparation. This is
an assumption, not a measured guarantee for trace-instrumented new sources.
Requesting five Slurm hours can protect accounting without extending scored work.
Official submission runtime must still satisfy its separate 4h30 container cap.
[Current official budget](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/submission.md#time-budget)
and [scoring](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/scoring.md)
were checked live during this review. All post-clock work, including diagnostics,
counts. Long-job four-hour prefixes have changed learning-rate horizons and are
not matching four-hour controls.

## Information value of the proposed packets

The exposed panel8 policy means resolve a real tradeoff: library change costs
+0.0982133820; MAL5 changes that policy by −0.1188780537; net MAL5 versus old MAL4
is only −0.0206646717. Panel9 MAL5 versus v4 is nearly tied, −0.0068875747.
[Complete raw-backed comparisons](../2026-10-10-primary-comparisons-complete.md).
The direct mean is sensitive to one topology; sensitivity describes uncertainty,
not a permanent veto. More optimizer seeds replicate eight topology units;
they do not create sixteen independent topologies.

| Packet | New jobs | Scored GPU-hours | Decision it changes |
|---|---:|---:|---|
| Fresh MAL4-old versus MAL5-new: 8 topologies × 2 seeds × 2 policies | 32 | 128 | Whether direct improvement transfers to a prospective panel |
| Missing MAL5-old on exposed panel8, optimizer 20261014 | 8 | 32 | Policy/library interaction on a complete four-cell panel |
| MAL4-union on exposed panel8, optimizer 20261014 | 8 | 32 | Whether retaining removed designs improves this admission policy |
| MAL4-old on exposed panel9, optimizer 20261015 | 8 | 32 | Extends direct old-MAL4 comparison to another eight exposed contexts |
| **Root's full proposed portfolio** | **56** | **224** | Fresh confirmation plus component and cohort attribution |

The fresh packet has first claim on performance evidence. Panel9 completion
removes a weak-reference problem without requiring new method development.
MAL5-old supplies the missing factorial cell; it may reveal a stronger policy,
but this outcome-selected cohort cannot establish fresh generalization.
Union diagnosis is useful because **v4 was replacement, not a superset**:
old has 145 entries, v4 166, union 216; 95 overlap, 50 old-only, 71 v4-only.
The prepared union preserves v4 order and appends the 50 restored entries.
Its endpoint tests retained coverage together with additional screening cost.

If runtime/source readiness or actual admission is tight, shrink the **proposed
unlaunched** union packet to T1171731913 and T375474331, saving six jobs/24 GPUh.
These contrasting, explicitly selected cases cost two new endpoints/8 GPUh.
On T117, MAL5 spends 3,600 seconds in audition and loses +0.355518 to old MAL4;
on T375, one extra batch spends 2,238 seconds and rescues v4's large regression.
This diagnostic answers a narrower question. Do not silently shrink a frozen
launched panel or count missing pairs as zero.

Six of sixteen MAL5 runs execute zero extra batches; one executes one, three
execute four, six execute five. Median MAL5 audition time is 3,600.5 seconds
versus old MAL4 panel8's 1,564.5. Winning against v4 does not attribute that gain
to extra search, especially in zero-extra runs. Full retained traces must decide
whether added coverage, changed admission, clock effects or stochastic paths
produced the result. Throughput and audition merit alone cannot make that claim.

## Mechanisms, controls and source plans

**Fresh direct comparison.** Freeze both policies/assets before inspecting new
results. Expect lower full-budget MAL5 feasible loss if its search tradeoff
generalizes. Alternative: a few fortunate topology/seed paths explain panel8.
Falsifier: the paired mean is neutral/worse or gains vanish across topology units.
Retain each topology's seed-averaged difference and case sensitivity; a better
fresh mean changes the recommendation question, not upload authority.

The prospective PCG64 draw uses `default_rng(20261010).integers(0, 2**31)`.
First eight draws are 460626202, 1873008750, 620205948, 66072986, 245583147,
63579780, 1046259628, 625640390. Optimizer seeds are **2026101001/2026101002**,
separate from topology seeds. These are proposed draws, pending the statistical
reviewer's exposure receipt and public-context descriptor checks; no Objective
generation was performed here. Public corpus/library overlap is recorded, not
treated as a universal legal exclusion. A draw previously used in policy fitting
must be labelled exposed or replaced by a preregistered draw rule before launch.

**MAL5-old missing cell.** Keep MAL5 code exactly fixed and swap only the endpoint
asset to old145. Compare with old MAL4 and new MAL4/MAL5 at topology/optimizer
20261014 pairs. Expect benefit from adaptive search if old coverage can exploit
it; alternative is library-specific selection or allocation timing. Falsifier:
the MAL5-old change is neutral/worse, or added batches displace useful refinement.
Compute `(M5new−M4new)−(M5old−M4old)` on complete paired rows. Historical controls
save 24 reruns/96 scored GPUh, but separate allocation dates retain a runtime
confounder; this is full-policy factorial evidence, not exact common-state causality.

**Union coverage.** Use exact MAL4 code, v4 prefix order and restored50 suffix.
Expect restored candidates to enter productive refinement if removal mattered.
Alternative: a larger screen changes the clock or sends other candidates into
different trajectories. Falsifier: no endpoint improvement despite measured
admission of restored starts, or no restored start survives. The latter rejects
this admission implementation, not the physical utility of every old design.

**Panel9 completion.** Keep exact old MAL4 and optimizer20261015 against existing
MAL5/v4/449 rows. Expect the direct candidate advantage to recur if panel8 was
representative. Neutral/worse direct losses weaken that claim; gains change the
exposed-cohort recommendation evidence. Existing panel9 outcomes have already
been inspected, so this remains exposed confirmation with date/runtime differences.

Exact package sources, independently read from prepared manifests:

| Name | ZIP SHA-256 | Asset / status |
|---|---|---|
| MAL4-old | `00c17cac9346cfbde20bade8c3bca5e534085dd783710005fe1830ea11a614d1` | old145; completed control source |
| MAL5-new | `44b6bd48edae832fc80c54a57fd493e9f2e6fbb042bc97e4c7f3803a021a7ae9` | v4 166; completed candidate source |
| MAL5-old | `57a1a4eeb848c70f45a506e847ceea59ac35b6c0b0c49badd998b7cb04a652cc` | old145; static valid, runtime untested |
| MAL4-union | `2642e792007a32584cae3460567692adc3de2643d9d93b8b790edfcc20002ff7` | union216; static valid, runtime untested |

Prepared manifests and [static validation](../../../run_data/day-review-20261010/prepared/static-validation.json)
bind all members. The historic runner source is
`ee05bc8da8038001e2f9ec2a8734d86addb5b80285b45405b9d67bbedfdbcaa5`.
Prepared package bytes do not qualify a new complete-history runner. Freeze a
separate future runner/serializer closure and executed hash before any new jobs.
Qualify producer and serialization together with candidate origin/parameters,
merit, feasibility, rung decisions, clock, winning design and state lineage.
Measure trace overhead inside the scored clock. A five-minute smoke cannot
qualify a branch that activates after roughly thirty minutes and runs toward
one hour. A bounded branch gate is mechanics evidence, never endpoint promotion.

**Common-state fork / structural relock alternative.** Prepare a future source
whose parent is exact MAL4-old. Save a documented-public, post-admission state
at a preregistered time, including parameters, moments, step counters, candidate
order, PRNG keys, prior feasible best and native clock. Compare (A) unchanged
carry, (B) moment-reset continuation and (C) a locally specified structural
relock plus that same reset. Relock means constructing a different physical
starting arrangement, then allowing charged descent to repair feasibility.
If C beats B, structural change has value beyond reset; if B alone wins, reset
explains the gain. If neither improves the endpoint, reject this intervention
at this horizon. Neither implies that all structural methods fail.

Two selected topology cases × three tails at a 60-minute prefix cost **24 charged
GPUh**, or **20 allocated science GPUh** if each common prefix is produced once
and all six three-hour tails are reconstructed correctly. Every branch still
charges the prefix, state restore and tracing against a four-hour clock; no
free prefix or compressed incumbent schedule. These are diagnostics, not fresh
policy endpoints. Current frozen rows cannot supply complete-state checkpoints.
The exact relock operation and new source do not exist yet; local mechanics,
control replay and clock/serialization qualification precede queue registration.
Do not budget these as deployment-ready afternoon jobs merely from parent hashes.

## Schedule toward the 20:00–22:00 review

Each actual-start deadline is `review − waves×255min − 30min`, excluding prior
source preparation/qualification and unbounded queue delay. Matching blocks
keep a topology/seed's policies together when dispatch order permits; rotate
block order across seeds rather than launching all controls first.

| Available concurrent science lanes, assumed | Full 56-job waves | Latest first actual science start for 21:00 closure |
|---:|---:|---|
| 29 or 28 | 2 | October10 12:00 |
| 24 | 3 | October10 07:45; already missed |
| 18 | 4 | October10 03:30; already missed |
| 10 | 6 | October9 19:00; already missed |

For a **single endpoint wave**, latest actual start is 15:15 for a 20:00 review,
16:15 for 21:00, 17:15 for 22:00. This per-wave cutoff does not promise all 56
jobs finish. With 29 lanes and first science at10:30, the hypothetical two-wave
closure is19:30; with actual first science12:00 it is21:00. Source qualification
must already be complete, and second-wave admission must follow without delay.

Morning: finish local source/trace checks and exact registration; retrieve long
results separately through the existing monitor. Admit source-qualified matched
blocks normally as Slurm allows. Midday: update expected closure from actual
starts and exact source-qualified queued IDs. At16:15, identify the actual jobs
whose full endpoints can contribute to21:00. A late queued run retains its full
horizon and may become overnight evidence; do not turn its short prefix into a
four-hour result. At21:00, review complete matched blocks and explicit missing
counts. The root's existing evening automation supplies the review; add none.

## Supervision, failures and overnight decisions

Use a zero-GPU, one-CPU, 2-GiB Slurm supervisor on a live-qualified CPU allocation,
not an A100 manager asking for zero GPUs in an unsuitable queue. CPU3 precedent
2952629 ran10h16m23s on v100-galvani/cn059; this is a dated successful choice,
not a current partition reservation. Its actual lifetime included science queue
waits. A proposed48-hour supervisor and seven-day controller wait are separate
limits: new worker admission must fit the supervisor's actual remaining lifetime
and the campaign's registered absolute finish, with terminal/retention margin.
Rejected admission saves a new full run; never cancel a released worker implicitly.

Retain exact scientific and control-plane failures. Original failed parents map
once to replacements: 2951700→2952632, 2951701→2952639, 2951702→2952631,
2951703→2952634, 2951704→2952633, 2951705→2952637, 2951706→2952636,
2951707→2952635, 2951708→2952630, 2951710→2952638, 2951715→2952642,
2951775→2952643, 2951776→2952640, 2951777→2952641.
No endpoint or best-of-retry is assigned to failed parents. Nineteen controller
timeouts are different failures: x15 jobs2951790–2951806 and x16 jobs2951815/16.
All17 affected x15 workers have separate validated observer closures. Long x16
workers still require actual terminal long-budget validation; x17 has no observed
controller failure at08:18. Gate2952571 completed; manager2952572 and CPU2
2952627 were cancelled without allocated time; CPU1 failed without numeric ID;
CPU3 completed. Preserve all these attempts rather than reporting one smooth run.

- If fresh MAL5 improves consistently, propose another prospective panel or
  appropriate hardware transfer; keep the scientific recommendation and upload separate.
- If MAL5-old improves while MAL5-new does not, freeze that candidate and propose
  a fresh direct test. Do not promote an exposed factorial winner alone.
- If union improves and restored donors explain admissions, propose an independently
  sampled union comparison. If only clock effects explain it, repair that bottleneck first.
- If direct panels tie, retain uncertainty and allocate the next approved packet
  to common-state attribution or a structurally distinct qualified candidate.
- If queues or qualification leave incomplete pairs, preserve them and revise the
  evening decision to the complete cohort; no automatic retry or overnight launch.
- If long harvests yield useful designs, freeze a new library and record its
  training lineage before drawing its next test panel. Keep 8/12-hour outcomes separate.

No submission, launch, retry, cleanup, push or frozen-source modification was
performed by this reviewer. Local arithmetic/hash checks pass; root should run
the shared repository audit after all review documents are assembled.

## Cross-review: marginal evidence, not just runnable volume

Nadia's objection is accepted: all56 proposed endpoints retain the incumbent
recipe. If a distinct four-to-eight-arm mechanism packet becomes source/clock/
serializer-qualified, its information value can exceed broad union tests or
second-seed repetition. Allocate first-seed fresh pairs across all eight cases
first; then choose replication, extra topologies or a qualified mechanism.
Eight more prospective topologies at one seed cost the same64GPUh as repeating
the eight-case panel at a second seed. More topologies target generalization;
repetition measures optimizer/clock variation. Existing evidence does not supply
matched variance estimates that make either option universally optimal.
Actual capacity changes what can run, not this marginal information comparison.
