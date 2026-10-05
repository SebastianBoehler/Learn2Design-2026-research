# Overnight independent-refinement launch

User approval: "agree, approved pls deploy", September27. NIGHT-REFINE-001
implements the [approved balanced proposal](2026-09-27-overnight-proposal.md).
Four serial lanes, three14400s science runs each; preferred10:00Berlin report,
modest overrun permitted. All full allocation ceilings remain04:35.

## Final outcome — September 28

All 17 registered allocations are COMPLETED 0:0 and retained. All twelve full
endpoints validate, with no failed/missing arms or incomplete panels. Last job
ended **09:22:47 Berlin**. Equal-case mean S/P/Q is .123748327/.188205574/.246277511;
P/Q deltas are +.064457247/+.122529184. Both also lose the fresh-group mean.
[Complete endpoint table and raw interpretation](2026-09-28-night-refine-final-results.md),
[final checkpoint and all retention receipts](../../run_data/night-refine/monitoring/final-checkpoint-20260928.json).
Keep submission 213; no promotion, upload or additional compute. Frozen source
and raw remain preserved. The snapshots below document the launch and earlier waves.

## Historical execution snapshots

**Full deployment completed20:49Berlin.** All176local tests, the zero-Objective
infrastructure gate and all four mechanics passed. The coupled S/P/Q design is
frozen before any full endpoint. All twelve science jobs are registered and
released through the controller as four serial three-job lanes. At20:50 all
were pending: four root jobs for resources/priority and eight valid afterok
successors. No scientific run has started in that snapshot.
[Deployment](../../run_data/night-refine/deployment.json),
[launch confirmation with exact identities and queue estimates](../../run_data/night-refine/launch-confirmation.json),
[decision](../../run_data/night-refine/decision.json).
The30minute heartbeat now monitors only these17registered allocations and is
configured for retention/analysis, with no further submission authority. Five
gate allocations are already terminal and retained. No retry or promotion.

At05:24Berlin September28, all eight wave1/wave2 jobs are COMPLETED0:0,
locally retained and validated against the registered frozen source. Thirteen
of17allocations are terminal and retained, including the five gates.
[First-wave checkpoint](../../run_data/night-refine/monitoring/first-wave-checkpoint-20260928.json),
[second-wave checkpoint and exact accounting](../../run_data/night-refine/monitoring/second-wave-checkpoint-20260928.json),
[current full census](../../run_data/night-refine/derived/summary.json).
The checkpoint binds all thirteen retention receipts by SHA256; each receipt
links raw files, logs, controller outcomes and exact allocation resources.

|Case|S loss|P loss|Q loss|P minus S|Q minus S|
|---|---:|---:|---:|---:|---:|
|C2|.183628258|.186362755|.179338310|+.002734497|−.004289949|
|C3|.177396991|.412896521|.413447082|+.235499530|+.236050091|
|N1|.194079454|.183624079|pending|−.010455375|pending|
|N2|pending|pending|pending|pending|pending|

All eight validated endpoints reached the14400s science horizon. Equal-case
stress mean deltas are P+.119117013 and Q+.115880071. P wins the first fresh
pair N1; Q wins C2 narrowly. Both lose C3 substantially. Overall and fresh
means remain unavailable: P lacks N2; Q lacks N1/N2. Missing endpoints are
arm-8 Q N1, arm-9 S N2, arm-10 P N2 and arm-11 Q N2. No failed arm.

P C2/C3 made five probes each, charging18.767s/19.070s; direct gains ranged
.000046–.001899 and.000009–.000489. P N1 made four probes, charging11.041s,
with direct gains.010946/.000287/.000729/.003267. Q C2/C3 made five probes
each, charging122.145s/117.750s; direct gains ranged.000217–.004037 and
.000105–.004041. Every completed arm reports zero cap overrun and zero live
insertions. Direct gains are local improvements over each probe's incumbent;
they must not be summed as the causal four-hour benefit against a separate S run.

Q's working coupled mechanism also fails to recover S's strong C3 endpoint.
Together with P, this further weakens live insertion as a sufficient explanation
for C3 harm. Timing-sensitive trajectory variability and opportunity cost remain
unisolated; these are single paired runs, not causal component ablations.
The N1 result is an observed complete-run win on that fresh case, not an
isolated causal probe effect, fresh-panel mean or reliable general improvement. Keep submission213 and complete the panel.

|Lane|Wave2 job / end (Berlin Sept28)|Wave3 running job / actual start|4h15 planning finish|
|---|---|---|---|
|1|2921296 / 05:02:20|2921297 / 05:02:49|09:17:49|
|2|2921299 / 05:04:52|2921300 / 05:05:14|09:20:14|
|3|2921302 / 05:08:15|2921303 / 05:08:50|09:23:50|
|4|2921305 / 05:18:08|2921306 / 05:18:14|09:33:14|

These actual allocation times supersede the dispatch estimates below. The
04:35allocation ceilings reach09:37:49–09:53:14. Planning times are estimates;
terminal status, validation and retention still need confirmation. Preserve
every14400s science budget.

Source: `eeae3efecbc5d9f9c83842a20868611f5c7bd542f8dacac8137f87801201c71e`.
Archive SHA256: `79ec7f5f3a30ca2469cf8aafecab9b19d677147c676be050dc91150843965748`.
[Preparation](../../run_data/night-refine/preparation.json),
[authorization](../../run_data/night-refine/authorization.json),
[tests](../../run_data/night-refine/prepared-eeae3efecbc5/tests.json),
[authentication receipt](../../run_data/night-refine/authentication-block.json).

## Interim trajectory diagnosis

[Hash-bound curve diagnostic](../../run_data/night-refine/monitoring/second-wave-trajectory-diagnostic-20260928.json)
compares timely feasible prefix minima for all eight retained arms. At3590s,
before the first3600s probe, C2 S/P/Q are.315878/.322903/.220425: Q's large
head start predates intervention. Its final win cannot all be credited to Q.
On C3, S improves from.439106 at3590s to.279371 at7200s and.177397 finally;
P/Q end.412897/.413447. This locates the missing progress but does not identify
its cause. P C3 charged only19.070s and recorded121400 total evaluations versus
S120824 (counts include probe calls), so a simple large-throughput-loss account
is unsupported. Clock-dependent trajectories can differ despite similar counts.
More observational records improve diagnosis, but do not reconstruct the
counterfactual S continuation of an intervened run. Future attribution needs a
matched continuation or timing control; deployment efficacy still needs the
complete wall-clock panel. No new experiment is authorized by this diagnosis.

## Mechanics outcome

All four mechanics are validated, with exactly matched S starts and unchanged
native state. P C2/C3 cost3.963/3.553s; Q C2/C3 cost107.481/98.696s including
78.346/70.088s derivative compilation. All eight Q directional checks passed.
Both adaptive branches reduced their radius after poor predictions and produced
actual feasible improvements. This qualifies mechanics only.
[Detailed mechanics evidence](2026-09-27-night-refine-mechanics.md).

## Frozen design

S is the complete submitted213 policy with common V3 physical observation and
all-call feasible archive. P probes source powers on the global feasible
incumbent, with100s charged allowance and no live-chain replacement. Q tests
adaptive coupled logit-coordinate steps, with240s charged allowance and no
live-chain replacement. Full numerical rules and readiness requirements are in
[the preregistration](../../lab/night_refine/preregistration.md).
Native x/m/v/age/best_x/best_merit arrays are retained before/after every probe.
Calls and persistence consume scored wall clock. Timing remains a confounder.
No scientific efficacy claim follows from unit tests or600s mechanics.

|Wave|Lane1|Lane2|Lane3|Lane4|
|---|---|---|---|---|
|1|S C2|P C2|S C3|P C3|
|2|Q C2|Q C3|S N1|P N1|
|3|Q N1|S N2|P N2|Q N2|

The approved six-pair S/P alternative was not selected because both Q mechanics
passed. N3/N4 remain unscored reserved public contexts. All four mechanics were
terminal and retained before full dispatch.

## Registered jobs and dispatch timetable

|Lane|Wave1|Wave2|Wave3|Estimated first start (Berlin)|
|---|---|---|---|---|
|1|S C2 / 2921294|Q C2 / 2921296|Q N1 / 2921297|Sept27 21:48|
|2|P C2 / 2921298|Q C3 / 2921299|S N2 / 2921300|Sept27 22:20|
|3|S C3 / 2921301|S N1 / 2921302|P N2 / 2921303|Sept27 22:47|
|4|P C3 / 2921304|P N1 / 2921305|Q N2 / 2921306|Sept27 23:11|

These21:48–23:12start times are Slurm estimates captured20:50Berlin, not
confirmed starts. Using a4h15planning allowance per full allocation and no
additional queue gaps gives the following illustrative windows:

|Lane|Wave1|Wave2|Wave3 / finish Sept28|
|---|---|---|---|
|1|21:48–02:03|02:03–06:18|06:18–10:33|
|2|22:20–02:35|02:35–06:50|06:50–11:05|
|3|22:47–03:02|03:02–07:17|07:17–11:32|
|4|23:11–03:26|03:26–07:41|07:41–11:56|

The dispatch planning finish was about10:33–11:57Berlin across the lanes,
subject to changing starts and queue gaps. Three04:35allocation ceilings would
instead reach11:33–12:57, still before any additional queue gaps. Actual warmup
may be shorter.10:00is a preferred report time, not a promised campaign finish.
Every science budget remains14400s; later waves use afterok dependencies.

|Case|Topology seed|Optimizer seed|Proposal seed|Role|
|---|---:|---:|---:|---|
|C2|2066915355|528124577|100408136|Prior large-gain stress case|
|C3|1773210922|2014637675|1929130604|Prior repeated-harm stress case|
|N1|1972874453|1860102110|2127651818|Fresh paired case|
|N2|803307938|216301858|2147008485|Fresh paired case|
|N3|674353796|105451146|793855190|Reserved for approved P-only alternative|
|N4|559171702|1133801693|1567125677|Reserved for approved P-only alternative|

[Base hashes and zero-score sampling receipts](../../lab/night_refine/bases.json)
freeze five public candidates, one excluded for source-power count. Exact prior
base/topology and donor-corpus exclusions passed; complete historical graph
isomorphism closure is not verified. No topology428 scoring.

## Retention and interpretation

Use `lab.night_refine.retention KEY` for exact registered terminal jobs, then
`lab.night_refine.analysis --write` for newly retained full outcomes. Preserve
all failures, logs, controller outcomes and allocation resource accounting.
Compare P/Q to tonight's S on each paired case; report the full equal-case mean,
stress/fresh groups, direct measured probe gains, cost and missing endpoints.
Historical S is secondary evidence, never chosen retrospectively as comparator.
No retry, requeue, cancellation of released jobs, cleanup, promotion or upload.
