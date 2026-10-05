# Concrete deployment timetable and preparation boundary

October 1, 2026, Europe/Berlin. The user requested the fourth lane as predeclared
seed replication if cluster capacity supports it. The recommendation is **three
methods on four fresh development bases, plus the conditional repeat lane,
finishing October 2 around 09:00**. The user approved the new **80 GPU-hour cap** and explicitly requested launch;
its frozen allocation ceiling is **76.4 GPUh**. SG/B and independent adapters
are implemented, locally tested and packaged. The autonomous CPU manager is
running, infrastructure is queued, and GPU qualification/admission remain
pending. See [current launch and exact scheduler evidence](launch.md).

The [machine-readable plan](../../../run_data/final-round-groundwork-20261001/campaign-plan.json)
and [local arithmetic checks](../../../run_data/final-round-groundwork-20261001/plan-checks.json)
record exact seeds, base hashes, source references, stage caps and missing readiness.

## Four independent lanes

| Lane | Scientific question and complete policy | Comparator / outputs |
|---|---|---|
| N | Reproduce exact submitted N, the strongest current measured control | Exact ZIP 3a12230a…; full feasible histories, runtime/source/lifecycle receipts |
| SG | Can sparse scaled physical moves, all-constraint modeling, radius memory and actual child insertion repay their charged cost? | Same bases/seeds as N; complete four-hour endpoints plus parent/child state, model ratios, all powers, probe/overrun costs |
| B | Can 32 saved full states, 16 active slots and protected depth plus rotation beat native destructive population evolution? | Same bases/seeds as N; full endpoints, exact saved states/RNG, actual active time, updates and overshoot |
| R2, conditional | Does the N/SG contrast persist under a second optimizer seed? | J1 N→SG at seed201002, then J2 SG→N at seed201003; four complete arms fixed before outcomes |

SG and B answer distinct architectural questions. Neither isolates a single
causal component. SG retains N's scalar global bias correction after targeted
moment reset; it does not claim fresh local-age Adam. B disables native
cross-population selection/kicks and declares per-chain update counters. These
changes are measured bundles. The fourth lane tests variance; it adds no topology.

The detailed [SG specification](../../../run_data/final-round-groundwork-20261001/physics-lane-spec.json)
and [B specification](../../../run_data/final-round-groundwork-20261001/optimization-lane-b-spec.json)
define their algorithms, normal rejection/skip outcomes, failure paths and checks.
The SG 60s/event and180s total allowances are soft work targets: an in-flight
compile/call can overrun; synchronize, charge and retain it, then start no further
probe work after exhaustion. All policies keep the official 14,400s score cutoff.

## Immutable proposed panel

Four consecutive draws use `random.Random(202610010801).randrange(1, 2**31)`.
No loss, overlap or source-count filter was applied. All contexts were constructed
without logging or Objective evaluation. Their exact bounds/pairs/problem specs
and hashes are in [panel contexts](../../../run_data/final-round-groundwork-20261001/proposed-panel-contexts.json).

| Base | Topology seed | Optimizer seed | Parameters | Source powers | Exact donor/history overlap |
|---|---:|---:|---:|---:|---|
| J1 | 2136319712 | 101002 | 184 | 9 | None |
| J2 | 263691908 | 101003 | 191 | 6 | None |
| J3 | 1024792114 | 101004 | 189 | 5 | None |
| J4 | 1232028393 | 101005 | 187 | 6 | None |

J1 is a concrete case reopened by removing the old1–8 power filter. Exact-string
overlap absence does not establish absence of graph/physical equivalence or the
hidden sampling law. These are development cases; later confirmation must remain
outcome-blind. Retain source-power count and overlap as descriptors, not gates.

Report initial-seed four-base comparisons separately from the two repeated pairs.
For a pooled N/SG summary, average planned repeats within J1/J2, then weight all
four bases equally. N/B primary comparison uses the common initial seed. Do not
impute a B repeat or selectively pool N repeats into its paired initial-seed test.

## Costs and horizons

Each lane requests one GPU,4CPU,32GiB,one task/node. Each complete science stage
allows **4h30 participant +10min independent validation**; mechanics/validation
allows25min per lane. Shared zero-evaluation infrastructure allows4GPUmin.
All allocated waiting, failed qualification and validation time count. Unused
headroom is unassigned; it authorizes no automatic retry or replacement.

| Option | Full science arms | Scored GPUh | Allocation ceiling | Proposed new cap | Latest admission / finish |
|---|---:|---:|---:|---:|---|
| Tonight,3lanes×2bases | 6 | 24 | 29.3167 | 32 | Oct1 12:45 /22:30 |
| Overnight,3lanes×4bases | 12 | 48 | 57.3167 | 64 | Oct1 13:55 /Oct2 09:00 |
| Overnight,3lanes×3bases +R2 | 13 | 52 | 62.4 | 64 | R2 by13:55; main lanes by18:35 /Oct2 09:00 |
| Recommended,3lanes×4bases +R2 | 16 | 64 | 76.4 | 80 | Oct1 13:55 /Oct2 09:00 |

The 64h four-lane option is a smaller alternative if that is the chosen cap.
It trades one independent base for two paired repetitions. The user wanted
groundwork early in the final round; retain both breadth and repetitions when
the new80h cap and capacity permit them. Evening's two bases are much more
vulnerable to case leverage. No option lengthens individual runs beyond four
scored hours. Queue admission is not guaranteed.

## Worst-case overnight sequence per19h05 lane

The table uses latest admission13:55. Earlier admission finishes earlier.

| Berlin | Main lanes N/SG/B | Conditional R2 lane |
|---|---|---|
| Oct1 13:55–14:20 | Own mechanics and source-bound validation | Own N/SG mechanics and validation |
| 14:20–19:00 | J1 participant, then validator | J1 N seed201002, then validator |
| 19:00–23:40 | J2 participant, then validator | J1 SG seed201002, then validator |
| 23:40–Oct2 04:20 | J3 participant, then validator | J2 SG seed201003, then validator |
| 04:20–09:00 | J4 participant, then validator | J2 N seed201003, then validator |

Each science cell contains a full4h score budget inside its4h30 participant cap.
If admission leaves insufficient room for the complete registered sequence,
persist not-run rather than shorten cells. A changed finish boundary needs a
revised approved plan; the timetable itself grants no authority to extend it.

## Capacity observation and deployment readiness

At **October1 08:21 Berlin**, the authorized read-only Galvani check confirmed
cluster/user/account, normal QOS and partition MaxTime3days. Fair-share was.661800.
Unallocated GPUs on nodes simply IDLE/MIXED were **zero**;73 physical unallocated
GPUs across all states included reserved/drained/flagged nodes. Four-lane
admission is **not established**. No job was submitted or changed. See exact
[capacity receipt](../../../run_data/final-round-groundwork-20261001/capacity/receipt.json).
Recheck scheduler admission only within the subsequently approved campaign scope.

Before launch, implement SG/B, exact state serialization and package closure;
test real producer/driver/validator seams, per-lane failure isolation, sparse
scoring and runtime mutation; freeze new root/nonce/source/assignments. Use the
successful corrected retained environment, not the stale live deployment file.
Each lane must own mechanics→own validator→own complete cases on cluster,
surviving SSH expiry and absent sibling outcomes. Failures stop only own
successors. Source/evidence persistence precedes optional diagnostics.

N passed the current pinned upstream static validator with seven warnings. That
does not execute its optimizer or qualify H100. All three executable packages are now frozen, with unchanged N bytes and
source-bound SG/B forks. Required local source/control tests pass; allocated GPU
mechanism qualification remains pending. The original plan checks establish
budget/timing consistency and remain historical preparation evidence. See [systems readiness](../../../run_data/final-round-groundwork-20261001/evolution-readiness-spec.json).

## Following this groundwork

October2: compare complete policies and seed effects before tuning. October3–6:
run a separately approved untouched confirmation panel and focused ablations of
any reproducible gain. October7: incorporate released Round3 evidence when it
appears. Before October12: qualify the chosen executable under official-profile
H100/container conditions if separately authorized. Aim for candidate/source
freeze October12 and submission preparation October13, leaving repair time.
The verified final deadline is October15AoE, **October16 13:59:59 Berlin**.
These are proposed milestones, not scheduled jobs, monitors or upload authority.
