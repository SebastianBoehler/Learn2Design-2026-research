# A three-lane decision campaign for Round 3

Prepared September 28, 2026. **Proposal, not launch authority.** No new cloud
resource has been inspected, allocated or changed. Submission 213 is unchanged.
Times below are Europe/Berlin. The official [timeline](https://github.com/artificial-scientist-lab/Learn2Design-2026#timeline)
was checked today: September 29 AoE ends September 30 at **13:59:59 CEST**.
Use 13:59 as the operational deadline, with an earlier upload target.

## The decision and why this allocation

The user chose to maximize the chance of a submission improvement, accepting
narrower evidence. Compare complete native N against mixed-clock S on three
unfiltered contexts, then give EXP121 C/R/U two complete four-hour comparisons
and repeat S/N/W on the first context. Native N has strong complete results;
adaptive initialization remains a lower-confidence opportunity supported only
by weak short near-ties. Changing power-refinement caps without changing their use is lower
priority after the night result. No short loss threshold cancels a full arm.

The full proposal uses **15 four-hour runs, at most three concurrent GPUs**:
three unfiltered contexts with S/N, C/R/U on the first two contexts, and a
second optimizer seed on the first context with S/N/W. W is selected from complete C/R/U results as defined below. This supplies three
outer examples for N, two for the initialization policies and one replication
check for S/N/W. It favors candidate discovery over broad generalization;
selection among these policies adds optimism to the observed best mean.

## Frozen choices to make before scoring

| Policy | Complete definition | Question |
|---|---|---|
| S | Submission-213 mixed native/reset-age Adam correction clocks; same attributed donor assets and 16-chain recipe | Current incumbent |
| N | Complete compatible native recipe with native correction clocks; same assets and search recipe | Does the incumbent's mixed clock still help on a broader sample? |
| R | S plus 64 screened starts refined for 24 steps | Equal-work initialization reference |
| C | S plus all 64 starts for 12 steps, then the best 32 for 24 additional steps, carrying moments and visited incumbents | Does selecting promising starts improve allocation? |
| U | Same 64-to-32 schedule as C; uniformly selected survivors using the original EXP121 selection seed | Is any C gain from selection rather than depth alone? |

R/C/U each add 1,536 evaluated initialization points. Their wall-clock cost can
differ; all of it is charged. These are **initialization** policies, not an
ongoing controller. Keep the original policy implementation/source lineage;
record new runtime and allocation identity. S reconstruction must be checked
against the submitted entry before treating it as submission-equivalent.

Prospective selection: the first three integers from the five-integer NumPy draw
`default_rng(2026092801).integers(1, 2**31-1, size=5)`. No outcome, source-power,
corpus-overlap or prior-history exclusion. Describe overlap if found; never
redraw because a case looks inconvenient. This is a public generator cohort,
not proof of the hidden topology distribution. Seed 428 remains reserved.

| Case | Topology seed | Optimizer/proposal seed |
|---|---:|---:|
| G1a | 1276646315 | 928101 |
| G2a | 2016296891 | 928102 |
| G3a | 852315707 | 928103 |
| G1b | 1276646315 | 928201 |

The public context preview is `run_data/deadline-panel-20260928/context-preview.json`.
It constructs five contexts without Objective evaluations; only the first three
are allocated after the user chose a narrower campaign. G2 and G3 each have nine
source-power coordinates and would fail the old 1–8 filter. Preserve base identity,
separate seeds, initial candidate identity, source/assets and runtime in each run.

## Three-lane timetable

Assume approval, source freeze and mechanics can finish by **12:00 Monday**.
This is a capacity plan, not a scheduler reservation. Each science slot allows
four scored hours and 30 minutes for construction, supplied warmup and retention.
Mechanics has five separate 30-minute allocations, arranged in two waves of at
most three lanes; verify each policy before release. Each runs a 600-second
scored prefix of its nominal four-hour schedule, leaving 20 minutes for setup
and retention. All five use the predeclared nine-power G2 context, exercising
the newly admitted source-count range. These smokes test mechanics, never efficacy.

| Berlin window | Lane 1 | Lane 2 | Lane 3 |
|---|---|---|---|
| Mon 09:45–10:55 | Local preparation, source closure and audit | Same local work | Same local work |
| Mon 10:55–11:00 | Zero-evaluation infrastructure smoke | Idle | Idle |
| Mon 11:00–11:30 | S mechanics | N mechanics | C mechanics |
| Mon 11:30–12:00 | R mechanics | U mechanics | Idle |
| Mon 12:00–16:30 | S G1a | N G1a | S G2a |
| Mon 16:30–21:00 | N G2a | S G3a | N G3a |
| Mon 21:00–Tue 01:30 | C G1a | R G1a | U G1a |
| Tue 01:30–06:00 | R G2a | U G2a | C G2a |
| Tue 06:00–10:30 | S G1b | N G1b | W G1b |

Science: **60 A100 GPU-hours**. Maximum science allocation: **67.5 GPU-hours**.
Five mechanics allocations add at most **2.5 GPU-hours**: approve at most
**70 A100 allocation-hours**, plus one five-minute infrastructure smoke: a hard
maximum **70 GPU-hours 5 minutes**, excluding unallocated queue time. No automatic
replacement runs or extra arms. These are hours, not a monetary quote; current
availability and account charging have not been queried.

W selection waits for **all six full C/R/U results across both contexts**, their
raw endpoint reconstruction and source retention. A per-lane dependency alone
is insufficient. Choose the lowest equal-case endpoint mean among C/R/U; exact
ties use R, then C, then U. Persist the choice before rendering W G1b and releasing **any wave-5 arm
(12, 13 or 14)**. The whole S/N/W repeat waits for this cross-lane barrier.
A missing/failed arm blocks this choice and does not silently select a surviving
method. `lab.deadline_panel.selection` implements this local decision. It does
not validate raw/source integrity or authorize release.

At the first complete three-case S/N panel Monday evening, report only an interim
result; the other predeclared cases still run. C/R/U does not depend on N winning.
Failures stop the affected dependency chain for diagnosis and preserve admitted
measurements. They do not remove a case from the denominator or trigger a retry.

If approval or queueing moves the start, shift complete slots. **Do not start
new A100 science after Tuesday 10:30**: this leaves termination by 15:00 and
protects qualification. Skip unstarted trailing blocks explicitly if necessary;
do not shorten the scored horizon or cherry-pick by interim score. A start later
than Monday 16:00 requires a revised reduced schedule, not an implicit extension.

## What the results change

For N versus S, average planned repeats within each topology, then average
the three topology means. For the selected W versus S/N, use the two common topologies with
G1 repeats averaged. For C/R/U causal comparisons, use the matched original
seed on G1/G2; do not give W an unmatched repeat advantage. Report signed deltas,
equal-topology means, both G1 replicate deltas, leave-one-topology-out means and
maximum harm. These diagnostics inform judgment;
no inherited win-count or harm veto substitutes for the target mean. Missing
cells keep the primary comparison incomplete. A no-feasible run requires the
official same-case random-search replacement; without it, keep the mean incomplete.

A complete favorable N mean supports N for H100 qualification. W becomes a
credible alternative if its complete common-case mean improves S and N and the
G1 repeat remains supportive; C−R and C−U separately indicate whether adaptive
selection contributes. Treat disagreement as uncertainty, not a hidden veto.
The final replicate follows whichever of C/R/U won the predeclared selection;
that choice is adaptive and its reused-topology repeat is not fresh confirmation. The scientific target is endpoint mean, not novelty.
An advantage dominated by one case is weak evidence, even when the mean is lower.
Do not build a topology router from this small panel. Nominate one complete
policy using all retained outcomes and state the selection uncertainty before
H100 testing. No automatic upload or unbudgeted follow-up is authorized.

## Backward plan: research to an upload decision

| Deadline / window | Deliverable |
|---|---|
| Tue 10:30–12:00, or by 15:30 after queue delay | Validate raw, complete means, repeat sensitivity; nominate one policy and freeze its ZIP |
| Tue 12:00–12:30, delayed latest 15:30–16:00 | Separately approved exact H100 runtime and package mechanics; no overlapping fourth lane |
| Tue 12:30–21:30, delayed latest 16:00–Wed 01:00 | Two complete H100 cases comparing selected candidate, S and N, in two 4h30 slots; if N is selected, only S/N are needed |
| Tue evening / Wed 01:00–08:00 | Retain evidence; inspect A100-to-H100 changes, container time, memory, imports, attribution and archive layout |
| Wed 08:00–09:00 | Present final candidate, evidence, remaining limitations and exact ZIP for user upload approval |
| **Wed 10:00 target** | Upload only if explicitly approved; verify the portal's exact receipt |
| **Wed 13:59 hard deadline** | Round 3 closes; retain 213 if no supported, qualified, approved replacement |

H100 proposal: candidate/S/N on G1a and G2a (at most six full runs, **24 scored /
27 allocation GPU-hours**) plus three 30-minute mechanics allocations (**28.5
maximum H100 allocation-hours**). If N is selected, S/N alone need four runs and
two mechanics allocations: **19 H100 allocation-hours**. These are transfer
checks on known cases, not new generalization cases. A100+H100 combined maximum
is **98 GPU-hours 35 minutes**, or **89 GPU-hours 5 minutes** if N is the only
challenger. These include the A100 infrastructure smoke.
H100 capacity, exact provider/IDs and official resource match remain unverified;
no H100 launch is implied by approving only the A100 campaign. Any unused lane
stays idle unless a separate useful test is approved.

If no new method merits qualification, retain 213 and avoid candidate-transfer
spend. If H100 is unavailable or qualification fails, report the limitation and
keep 213 for this round; do not quietly substitute A100 results as transfer proof.

## Readiness and authorization

See [runtime review](2026-09-28-experiment-readiness.md). The generic local runner
is not a durable scheduler. Use the focused campaign factory/worker, charged
trace persistence, captured dependency closure, an external process deadline,
and the existing exact-ID Slurm controller. Verify mechanical invariants and
finalization on the actual authorized GPU runtime before any full arm.

Before connecting, freeze Galvani / `gfh527` / `gehler` / `a100-galvani` /
`normal`, then complete [ML Cloud preflight](../operations/mlcloud.md) against
live state. Register only this campaign's exact new IDs. One scoped heartbeat
may follow those IDs after launch approval; notify on completion, failure or a
decision-changing change. Closed-night authority and its deleted monitor are
not reused. Storage cleanup and Codabench mutation remain outside this proposal.
