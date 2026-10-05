# Four-lane schedule through October 7 — authorized and running

The human approved night scheduling, then explicitly confirmed work through October7
with interruption/rescheduling allowed. Working cutoff: October7 23:59:59 Berlin.
The initial manager failed before GPU work. After specific approval, the three
old pending managers were cancelled and the corrected schedule was launched.
[Verified new jobs and allocated runtime](relaunch.md); [initial failure evidence](launch.md).
Four concurrent GPU slots; four predeclared waves reserve1120560 GPU seconds
(311.266667GPUh), including qualifications, validation, slack and infrastructure.
The old60h campaign remains closed. No old nonce/job/source is reused.

## Four streams and decision-changing questions

| Policy | Question | Success check |
|---|---|---|
| N — exact submitted366 | What does the current reference achieve on new cases? | Exact ZIP, own qualification, full feasible endpoint |
| SGR — exact retained candidate | Does the complete-policy gain replicate? | Common outcome-blind panel, signed paired means, seed dispersion |
| NP — exact native no-probe control | How does the native fork compare without the probe/archive bundle? | Declared disabled mechanism, native clock, full endpoint |
| R — N/SGR paired seed replication | Does the gain survive optimizer-seed variability? | Predeclared L1/L2 repeats, exact anchors, full endpoints |

The first three slots execute N/SGR/NP on L1–L4. R executes exact N and SGR on
L1/L2 with repeat seeds403001/403002, four full arms. R is a planned scientific
stream, not a replacement after another lane fails. L1/L2 are selected by index
before outcomes. Compare initial four-case means separately from within-topology
repeat means. N/SGR/NP are prepared exact copies of the retained packages.
Gdistinct remains a separate prepared diagnostic candidate. The measured duplicate
loop wastes1.821956s; that alone does not justify dedicating16GPU science hours
to its four-case comparison before more informative seed replication. It changes
only six policy lines and scientific identity. It preserves
the repaired geometry, native optimizer and declared probe schedule. It has no
new result and is unqualified. Its introduction does not assert derivative
correctness, finite-scale fidelity or expected improvement.

| Policy | Prepared ZIP SHA256 |
|---|---|
| N | 3a12230a9f149048fdf963b98a527f5e7787a808b8da8e7cba6f6b6b075c2e96 |
| SGR | dd17e7da9408be50b3ac140a7e6d0ee8253619e17ac0b06f337cdde3a8637e24 |
| NP | 25214a283e9fd4d33ccc61f62ded0b08f1f47d8a7637ef2ccaf4b16e189884a3 |
| Gdistinct | f3e2833e8c7171d07e17bff72a9765e88f40b914584eefc41c0f5abc5352d7e0 |

Gdistinct scientific source:
e4711c29d90d06a9700c71f4db0d7cb87fa6f22e3a80fa7f602c707c81d434b1.
[Prepared manifest](../../../run_data/review-20261003/prepared/preparation.json).
This is a package/source identity, not a complete campaign-control freeze.

## Exact panel and qualification

Four consecutive Random(202610030127) draws, with no source-power or outcome
filter. Context construction made zero Objective evaluations. These are new
campaign draws, not a claim about every public donor/corpus overlap. Retain the
full public context/base identity in [panel.json](../../../run_data/review-20261003/prepared/panel.json).

| Case | Topology seed | Initial optimizer seed | Separate repeat seed |
|---|---:|---:|---:|
| L1 | 517768070 | 303001 | 403001 |
| L2 | 227491392 | 303002 | 403002 |
| L3 | 2050430004 | 303003 | 403003 |
| L4 | 2084831767 | 303004 | 403004 |

All methods use each case's same topology/base and optimizer seed. A repeat adds
another optimizer seed, not another topology. Average repeats within topology,
then weight topologies equally. J2/K2/K3 remain diagnostic historical cases,
outside the new primary mean. Do not select the final winner by selected J2.

Each slot needs own600-scored-second qualification for every method it executes
before science; R qualifies both N and SGR. Use the
existing explicit qualification context retained in panel.json. Gdistinct separately
needs current-parent directional-derivative and finite-displacement diagnostics
through public Objective calls after logging, with charged cost and actual
sensitivity/power/feasibility retained. Define and test its diagnostic validator
before dispatch. Record inaccurate/worsening predictions without hiding samples.
Require declared execution/legal identity and real distinct proposal/rejection
mechanics; qualification need not require an insertion or positive gain.

A qualification failure stops that lane. It does not launch a replacement policy
or shorten science. Native clocks remain native; no artificial matching work.

## Allocation envelope and timeline

Frozen target: SSH `mlcloud-galvani`, cluster `galvani`, user `gfh527`, account
`gehler`, partition `a100-galvani`, QOS `normal`. Live October3 preflight confirms
these identities, normal72h maximum, account association, partition state,
capacity/fair-share and exact retained dependency versions. Slurm's live clock
uses Berlin time. Two unrelated pending jobs are preserved and never adopted.
[Preflight receipts](../../../run_data/october3-20261003/live-preflight.txt).

Each1-GPU lane requests4CPUs/32GiB. Each CPU manager requests1CPU/4GiB and
48h maximum. Managers have predeclared October3/4/5/6 start eligibility; queue
starts remain unknown. Managers wait for predecessor scientific validation and
exact terminal accounting before starting their own infrastructure/science.
Four-wave source, control and nonce closure lives under
[the frozen deployment](../../../run_data/october3-20261003/corrected-v3/deployment.json).

Per qualified method reserve1500s:1440s participant cap with600s scored horizon,
then60s validation. Every science stage reserves16800s:16200s participant cap,
including full14400s scored horizon, then600s validation. Bookkeeping allowance
is900s per lane. Infrastructure adds240GPU seconds per wave.
Primary lanes reserve19h20 each; the paired repeat lane reserves19h45.
Per-wave maximum:3×69600+71100+240=280140s=77.816667GPUh.
Four-wave maximum:1120560s=311.266667GPUh;256h are full scored science horizons.
These are reservations, not measured spend.

| Wave | CPU manager eligible from (Berlin) | Cluster validation finish bound (Berlin) | Contexts |
|---|---|---|---|
| W1 | October3 02:00 | October4 06:00 | Prepared L1–L4 |
| W2 | October4 00:00 | October5 10:00 | Four new unfiltered contexts |
| W3 | October5 00:00 | October6 14:00 | Four new unfiltered contexts |
| W4 | October6 00:00 | October7 23:14:59 | Four new unfiltered contexts |

W2–W4 use consecutive Random(202610030203) draws without scoring/filtering.
The complete public contexts, topology/base identities, optimizer/repeat seeds
and zero-evaluation receipts are frozen in context-receipt.json. All16 topologies
are distinct. Slot mapping rotates N/SGR/NP/R by one position per wave.
Every wave repeats its first two cases in N/SGR/SGR/N order with paired new seeds.
No node-randomization or causal isolation is claimed.

For each wave, latest allocation admission is its finish bound minus19h20 for
primaries or19h45 for R. Final-wave latest starts are October7 03:54:59 and
03:29:59 Berlin, respectively. A late allocation fails before Objective work;
a lane never shortens an arm to fit. October7 final45min is reserved for local
retention, comparisons and closure. SSH/MFA loss can delay local transfer; record
remote-retained/local-pending evidence instead of extending GPU authority.

## Durable ownership and stop rules

A fresh focused wrapper under lab/october3_campaign reuses held-submit/runtime
primitives and the preserved method-agnostic worker/validator from successful
October2 allocations. It does not execute historical campaign plan/dispatch gates.
All four CPU managers are submitted now with future scheduler eligibility. Their
own loops survive workstation disconnection; desktop heartbeat only observes.
Each GPU allocation owns its qualification/science/validation succession.

The infrastructure job must finish before four science allocations are released.
All four previous-wave lanes must be scientifically validated and exactly terminal
before successor infrastructure is admitted. Full worst-case GPU maxima are
reserved before submission. Held and pending work counts against reservations.
Failed qualifications stop their lane; healthy released siblings finish.
A failed/incomplete wave prevents all later GPU admissions. There are no automatic
retries, replacement policies, or cancellations of released jobs.

The held-submit controller binds cluster/user/account/partition/QOS/source/script
and unique nonce before release. Lost acknowledgement recovers the same nonce,
never another sbatch. Allocated managers settle exact terminal accounting and
result hashes. Only registered exact IDs may be observed or changed. Preserved
raw/runtime/source/state/checkpoints/log/driver/validator receipts outrank summaries.
Source freezing excludes bytecode caches. Local transfer must hash-match.

The existing learn2design-four-lane-review-through-october-7 heartbeat runs every
30min through October7 23:59:59 Berlin. User authority now includes the schedule.
It observes, retains and analyzes this bounded deployment; no additional waves
beyond these four. Notify on meaningful progress, failures, required action or
completion. The prior October2 heartbeat remains paused.

## Readiness

Four independent reviews, local fixes/regressions, exact packages, unscored
contexts, fresh wrapper and source/control preparation are complete. Integrated
checks and launch receipts establish actual queued/running state in STATUS.md.
Gdistinct remains unqualified and outside this scheduled campaign. Submission366
is unchanged. Uploads, commit/push, remote cleanup and released-job cancellation
require their own explicit user direction. Interruption/rescheduling can be applied
to these exact registered jobs when the human requests it.
