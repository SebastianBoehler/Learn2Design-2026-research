# Current Learn2Design status

**October 8 full overview:** [25-page chart report](output/pdf/Learn2Design-overview-20261008-full.pdf)
and [evidence summary](docs/research/overview-20261008-full.md), frozen at 20:06 Berlin
in the annotated October 5 design. Includes 209 recent four-hour endpoints, 89 added
since the [morning report](docs/research/overview-20261008-morning.md), full case panels,
historical raw, official rounds, diagnostics and a searchable file inventory.
MAL gains −0.197432 over 12 first-seed contexts (11/12 better); the newly sampled
panels 2–3 gain −0.232615 (7/8). MA gains −0.073244 on 12 topologies × two seeds,
but −0.084533 on MAL's identical 12 seed contexts (9/12): this corrects the 19:15
summary's seed-count comparison. PTC2's complete fresh panel loses +0.011453.
No x9 final is locally retained. No cloud or portal readback was made. Submission
449 stays current. The [01:03 report](docs/research/overview-20261008.md) and morning
snapshot preserve their earlier cutoffs.

**New thread start here (October 8, ~21:50):** [handoff: MAL lead, x9 running](docs/research/2026-10-08-handoff-mal.md),
then [first principles](docs/research/2026-10-08-first-principles.md). Earlier: [handoff: from borrowing donor basins to generating
structures](docs/research/2026-10-08-handoff-structure-generation.md) (October 8,
09:30 Berlin; includes the prompt). Previous: [geometry handoff](docs/research/2026-10-07-handoff-geometry.md).
Measured mid190 gap at tip `402217f3`: N plateau ≈ +0.45 vs case-6 ≈ −0.57
(gap ≈ 1.02) — [basin package](docs/research/basin-gap-20261007/README.md).

October 8, ~09:45 Berlin: MA official-seed Round 3 panel complete vs fresh exact 449:
−0.233 over 8 cases (6/8 better, leave-one-out −0.29 to −0.17; case 4 −0.467, case 1
+0.099 against a lucky 449 control 0.090); absolute A100 mean MA −0.032 vs 449 +0.202.
Decision gate unchanged: MA on fresh panel 1 (x2, ~11:20). Handoff for the next thread:
[structure generation](docs/research/2026-10-08-handoff-structure-generation.md).

October 10, **22:40 Berlin**: **all60 registered four-hour science workers
completed0:0; no workers remain running or queued in these two deployments.**
The last24 corrected C/R/CR workers ended22:33:15–22:36:32. All30 original
endpoints and six early corrected endpoints validate. Complete raw histories
for the last24 are being downloaded and checked in one owned local retainer;
full C/R/CR performance remains pending. Keep Claude’s separate gap-fill
diagnostics outside this four-hour panel. Submission449 stays current.
[Terminal accounting and retention](docs/research/review-20261010/first-wave-closure.md).

October 10, **22:34 Berlin**: **all11 gap-fill diagnostics are retained and
hash-verified; preregistered readout complete.** Slurm: jobs01–02 COMPLETED0:0
with qualified frozen verdicts. Jobs03–11 are FAILED1:0, after `status: success`
payloads with full histories. Their in-allocation verifier hard-codes the
engineering seeds, so it rejected all other contexts. A separate local diagnostic
skips only that assertion and requires the registered seeds. All11 pass, and the
controls reproduce their frozen verdicts. R1: the union re-admits predicted
old-only entries on6/6 contexts. R2: all three rungs finish under1800 s on all10
union runs; T375 takes1780/1784 s. R3: both new packages run end-to-end.
R4: the exact ordered list differs, but the 2100 s MAL4-old admitted set equals
the four-hour set on T1171731913 (16/16). Preregistered decision:
`coverage_restored`; union four-hour arms test a live mechanism. No endpoint
inference. The24 corrected science exports remain due ~22:34–22:40. Submission449
stays current. [Results, failure cause and receipts](docs/research/review-20261010/gap-fill-diagnostics.md).

October 10, **21:38 Berlin**: **gap-fill diagnostics RUN on the11 free GPU
slots** while the24 corrected C/R/CR science workers finish. Human request
~21:12 (Cowork handoff, "De-risk Option A"). Fresh deployment
`day-review-20261010-gapfill-82d36382`: worker repo byte-identical to
corrected-99c758f6; only its validator copy registers MAL4-union216/MAL5-old.
Infra gate2954558 COMPLETED0:0, zero Objective calls. Eleven2100-scored-second
qualification-kind jobs2954562–2954564 and2954566–2954573 all actually started
21:37:09 (cutoff22:15) and pass runtime admission; ends expected ~22:15–22:20.
Job12 (MAL4-old T321114008) stays unsubmitted: no slot under the36 cap
(24 science +1 other-thread pending CPU job2953807). No existing job touched.
These are audition/engineering diagnostics for Option A (preregistered R1–R4),
not four-hour evidence. Submission449 stays current.
[Portfolio, predictions and launch receipt](.journal/day-review-20261010/gap-fill/LAUNCH.json).

October 10, **20:55 Berlin**: **all30 original four-hour science endpoints now
validate**, including24 primary arms and six separate optimizer repeats. The
original retainer finished0; its former active ownership guard is historical.
Both deployments revalidate exact source/registration identities. The24 later
corrected C/R/CR workers remain RUN healthy, none queued; estimated exports
22:34–22:40 plus overhead. Six early corrected science endpoints remain validated.
On the two repeated topologies at optimizer2026101002, mean loss is MAL4-old
−0.09768033, MAL5-new−0.11262778, L−0.13875778. L beats MAL5-new on both repeats;
this differs from the eight-topology primary ordering and does not establish
broader superiority. Keep repeat and primary means separate. Submission449 stays
current. [Complete original retention and separate repeats](docs/research/review-20261010/first-wave-closure.md).

October 10, **20:40 Berlin**: **the full eight-topology MAL4-old/MAL5-new/L
primary comparison now validates** from all24 retained four-hour histories.
Mean loss: MAL5-new−0.17495566, MAL4-old−0.15313193, L−0.14422969.
MAL5-new gains−0.02182374 against MAL4-old,5/8better, but one-topology omission
can reverse that small mean. L loses+0.03072598 against MAL5-new,2/8better;
all omission means favor MAL5-new. Two optimizer repeats remain separate and
their raw retention is incomplete. All six early corrected C/CR endpoints
validate;24 later corrected workers RUN healthy, none queued, estimated exports
22:34–22:40 plus overhead. No full C/R/CR comparison yet. Submission449 stays
current. [Validated panel, paired differences and limits](docs/research/review-20261010/first-primary-results.md).

October 10, **20:25 Berlin**: **all six early corrected C/CR four-hour endpoints
validate from complete retained histories**. Their read-only retainer finished
successfully; exact closures preserve source, package, runtime and seed identity.
All24 later corrected workers RUN, none queued, with healthy controllers; exports
remain estimated22:34–22:40 plus overhead. The original wave has23 validated
histories and its existing download continues. The eight-topology comparison is
not yet complete; the two optimizer repeats remain separate. Submission449 stays
current. [Validated early-six receipts](docs/research/review-20261010/first-wave-closure.md).

October 10, **19:40 Berlin**: **six early corrected C/CR science workers
completed0:0;24 corrected workers RUN, none queued**. Their exact terminal
exports match registrations; full-history verification is now active in a
separate corrected cache. All24 remaining controllers validate. The original
wave remains30 completed;15 full histories already validate and its existing
read-only download continues. Comparative performance remains pending until
matched raw validation. The later24 endpoints remain estimated22:34–22:40 plus
overhead. [Terminal evidence and independent retention](docs/research/review-20261010/first-wave-closure.md).

October 10, **18:34 Berlin**: **30 original daytime science workers completed0:0;
all30 corrected C/R/CR science workers RUN, none queued**. Original result exports
match registered identities; full raw histories are being fetched and verified,
so comparative four-hour performance is not yet validated. Original terminal
times18:28:10–18:32:54 freed capacity; the24 later replacements actually started
18:28:31–18:31:01 and pass runtime. All30 active controllers validate. Six early
replacement endpoints are expected around19:35–19:40; later24 around22:34–22:40
plus overhead. Full budgets remain exact. The read-only local retainer is active;
future monitors must check its exact ownership before duplicating downloads.
[Exact completions, timetable and retention](docs/research/review-20261010/first-wave-closure.md).

October 10, **17:36 Berlin**: SSH access is restored. **36 experiments RUN and24
are eligible PENDING**, all waiting for `QOSMaxJobsPerUserLimit`; none remain
held. The30 healthy original experiments continue. Fresh C/R/CR qualifications
2953849/2953850/2953851 completed0:0 at15:29:59/15:30:00/15:30:51; retained raw
histories and semantic checks validate all three. All30 fresh replacement release
proofs match frozen sources, packages and qualification identities. Three C and
three CR replacements actually started15:30:23–15:32:53 and pass allocated
runtime. All60 active controllers match their registered owner/commands. No new
four-hour endpoint yet. Estimated endpoints: original30 around18:23–18:30;
running replacements around19:30–19:40, remaining24 around22:30 or later if
allocation begins after the first wave. Full budgets remain unchanged; later
starts are authorized. [Verified resumption and exact timetable](docs/research/review-20261010/corrected-cr-qualification-launch.md).

October 10, **15:29 Berlin**, before reauthentication: live observation was blocked
by SSH `Permission denied (keyboard-interactive)`. The last verified live state
is15:14 Berlin:30 existing science RUN, three fresh qualifications RUN and30
fresh science held; all63 active controllers validate. Authentication loss does
not terminate the detached clients or their pre-authorized release checks.
Qualification/completion state was unknown until the17:36 live readback above.
[Exact access failure and retained cutoffs](.journal/day-review-20261010/individual-dispatch/access-expiry-1529.json).

October 10, **14:56 Berlin**: **30 existing experiments RUN and all30 corrected
C/R/CR replacements are admitted, held behind fresh qualifications**. C2953849
and CR2953850 and R2953851 RUN with passing allocated runtime.
Fresh infra2953846 validates COMPLETED0:0. All33 new numeric
registrations and controller owner/commands validate. The correction passes all
three retained histories and2381 tests. No fresh qualification has completed yet.
Numerical packages/seeds/four-hour budgets are unchanged. The human authorized
later science starts for these30 replacements; they have no actual-start cutoff
and may finish after the21:00 review. Original failures and zero-evaluation
closures remain. [Corrected source, registrations and timetable](docs/research/review-20261010/corrected-cr-qualification-launch.md).

October 10, **14:31 Berlin**, before correction deployment: **30 new four-hour experiments RUN; none queued**.
All20 MAL4-old/MAL5-new controls and ten L arms run.29 actual allocations began
14:23:19–14:23:49; the final L request2953769 began14:27:50. L and both controls
have validated successful semantic qualifications. C/R/CR qualifications failed
their frozen trace check after successful optimization; their30 held science
requests closed unreleased with zero Objective calls. A local exact-history
replay proves a verifier bug: repeated batches matched to earlier occurrences
instead of their next ordered occurrence. All remaining checks pass under a
local diagnostic matcher; original FAILED outcomes remain unchanged. All30
active controllers have verified ownership/commands. No four-hour endpoint yet.
[Qualification failures, proven cause and retained evidence](docs/research/review-20261010/qualification-order-failure.md).

All60 experiments had numeric admission by13:43. Qualification IDs2953703–
2953708;60 science IDs2953709–2953769 **excluding2953758**. Infrastructure
gate2953697 completed0:0. The first individual gate2953668 failed our batch-only
GPU-variable check before CUDA; a fresh step-aware source fixes that check.
All66 detached controllers match their exact registered user/command and survive
SSH logout. The human explicitly accepted logout survival; login-host restart
survival is unqualified. SSH authentication is restored. The earlier seven
pre-ack sbatch I/O failures and V5 local failure remain preserved.

All six qualifications are terminal. Healthy four-hour endpoints are estimated
around18:23–18:28 plus initialization/export overhead. The monitor cannot patch
frozen gates or retry failed
requests. The later explicitly authorized fresh replacements are recorded above.
Normal Slurm policy allows36 concurrent jobs/GPUs and300 submitted; no own
four-lane restriction. The original deployment had16:15 zero-evaluation skips;
the separately authorized corrected replacements have no actual-start cutoff.
The portfolio is40 new C/R/CR/L methods plus20 MAL4-old/MAL5-new controls,
eight fresh topologies plus two separately reported optimizer repeats.
[Actual registrations, source fix and timetable](docs/research/review-20261010/individual-srun-launch.md).

At13:18 Berlin all original long workers also validate complete. Twelve-hour
2951817/2951818 endpoints are−0.3572605024 and−0.2414330879, separate from
eight-hour diagnostics and four-hour science. Original95 now81complete/
14worker failures/0running/0queued; all14 replacements and CPU3manager close.
All88 four-hour endpoints validate;21 original controller timeouts remain real
failures beside distinct observer closures. Submission449 stays current.
[Final long diagnostics](docs/research/review-20261010/long-diagnostics.md).

The12:28 authentication expiry is historical; the human reauthenticated before
the new launch. [Preserved access failure](.journal/day-review-20261010/alternative-submission/access-expiry-1228.json).

October 10, **12:15 Berlin**: **interactive CPU execution succeeds, and interactive
GPU admission succeeds**. Fresh CPU job2953611 completes0:0 oncn057 with a
two-second payload and verified durable identity/result. One-A100 job2953612
is accepted and queued, then ends at the15-second allocation wait limit with no
allocated node or GPU execution. The client reports requested nodes busy;
terminal accounting is CANCELLED0:0. First interactive job2953609 reachedcn057
but failed our CPU-count assertion: Slurm allocated two CPUs for one requested.
That local probe failure is retained separately. These three numeric diagnostic
admissions narrow the seven pre-ack sbatch I/O failures to the batch path; they
do not establish its exact errno or qualify an unattended alternative launcher.
**All60 science jobs, six qualifications and manager remain unqueued.**
[Interactive-versus-batch evidence and exact registrations](.journal/day-review-20261010/alternative-submission/REPORT.md).

October 10, **11:55 Berlin**: **three authorized tiny scheduler tests also fail
before admission**, including two CPU-only requests and one single-GPU request.
Each requested one CPU,1GiB and one minute, with a two-second, zero-Objective
payload. A CPU variant explicitly exports three named, nonsecret settings.
All receive the same script/environment I/O rejection; exact nonce reconciliation
finds no queue/accounting matches or numeric job IDs. Own normal counters are
2/36 running jobs/GPUs and2/300 submitted jobs. Account normal has2/1225 running
jobs; exposed GPU/time-minute caps are unset. Lustre user quotas are unset;
group block use is about43% of its limit. Ancestor association rows are not
visible to this user, so hidden limits remain unverified. Five controller and
adapter modules match the previously successful recovery source exactly.
These checks find no exhausted visible quota or demonstrated local fix; they
do not establish a cluster-wide outage or the exact controller errno.
**All60 science jobs and six qualifications remain unqueued.** Seven actual
Slurm rejections are retained; V5 remains a separate pre-sbatch local failure.
[Own-side diagnosis and exact test receipts](.journal/day-review-20261010/our-side-diagnosis/REPORT.md).

October 10, **11:33 Berlin**: **the newly authorized deployment attempts still
fail before Slurm admission**. SSH remains authenticated. Fresh V4 and the
corrected V6 diagnostic both receive the same controller script/environment
I/O rejection, without numeric job IDs. V6 clears inherited environment and
explicitly supplies the eight required settings, making a launcher setting
unlikely. V5 stopped locally because the diagnostic omitted `WORK`; it never
called `sbatch`, and that failure is retained separately. Exact V4/V6 nonce
reconciliation finds no admitted jobs. All45 copied source bytes match the
previous frozen source; all104 focused control-plane tests pass. Controller
logs remain inaccessible through the current SSH setup; the exact failing
operation and errno require operator diagnosis. The updated support request
is prepared and unsent. **No qualification, manager or science job is queued**;
the60-row portfolio remains blocked/unreleased. Original long workers2951817/
2951818 continue independently. [Fresh attempts and diagnostic evidence](.journal/day-review-20261010/fresh-submission-diagnosis.md).

October 10, **09:37 Berlin**: **four new candidates are prepared; Slurm submission
is blocked by a controller I/O rejection**. The human authorized independent
Slurm admission, removed the four-lane limit, and prioritized information before
tonight. The frozen portfolio has60 four-hour jobs:40 C/R/CR/L new-method runs
and20 matched MAL4-old/MAL5-new controls. Eight fresh topologies form the primary
panel; two fixed topology repeats remain separate. Static validation passes;
no new package qualification or science job has been submitted. The failed
infrastructure attempt returned no numeric ID. The human approved one fresh V3
probe; it was also rejected with the same controller I/O error. Exact nonce
queue/accounting checks find no admitted job for either attempt. No new GPU
worker executed. Both failures and permanent nonce reservations remain preserved;
there was no automatic retry. At09:35 the exact frozen request passes Slurm's
validation-only mode and Bash syntax checks. Current submission environment has
no `SBATCH_*` overrides. Validation skips controller script/environment writes;
the actual controller error and errno require operator logs. This points to
controller persistence rather than an invalid resource request. No job was
submitted by validation. [Diagnosis and receipts](.journal/day-review-20261010/submission-diagnosis.md).
Local static checks and `make audit` pass,including2374 tests. Runtime source45
files remain frozen and verified; engineering/performance qualification is pending.
[Review, new mechanisms and exact schedule](docs/research/review-20261010/SYNTHESIS.md).

Both eight-hour diagnostic endpoints2951815/2951816 validate complete:
−0.3402191022 and+0.4109683832. All four long workers are now validated, as
reported above; changed-horizon schedules and checkpoints remain separate from
four-hour science. The existing21:00 review and read-only monitoring continue.
Submission449 stays current.
[Long diagnostic evidence](docs/research/review-20261010/long-diagnostics.md).

October 10, **06:39 Berlin**: **all14 replacements and their manager completed**.
Both primary comparisons validate: MAL4-v4−MAL4 is8/8,mean+0.0982133820 worse,
4/8better; all one-topology omission means favor MAL4. MAL5−v4 is16/16,
mean−0.0628828142,12/16better; panel8 improves while panel9 remains nearly tied.
Direct MAL5−MAL4 remains−0.0206646717 on8/8,6/8better,with omission-sign reversal.
Keep MAL4 recommendation; a gain over weaker v4 does not establish robust superiority.
MAL5−449 now complete16/16,mean−0.2696174791,14/16better,zero missing controls.
All88 four-hour science endpoints validate; parent failures and retry lineage retained.
Original95 remains77complete/4running/14worker failures;19 known controller
failures unchanged. Real controller/terminal receipts and14-child manager result
validate. Only four long workers remain RUNNING,nonequeued; no new failure or retry.
Submission449 stays current. Estimated results09:05 diagnostics,13:14–13:19
harvest Berlin,October10; long science remains separate from four-hour performance.
[Complete primary comparisons, lineage and reasoning](docs/research/2026-10-10-primary-comparisons-complete.md).

October 10, **05:17 Berlin**: **five registered replacements completed and validated**.
Three recovered panel8 v4 arms all beat MAL4; the library contrast now5/8,
mean+0.0620235005 worse,3/5better,three missing. Earlier two-survivor mean+0.3877
did not describe every case. MAL5−v4 now13/16,mean−0.0622226027,9/13better,
three missing; complete panel9 remains nearly tied. MAL5−449 unchanged13/16,
three missing failed controls. All79 four-hour science endpoints validate;
registered retries preserve parents/package/source/seeds/budget and are used once.
Original95:77complete/4running/14worker failures. Replacements:5complete/9running;
all four long workers and CPU-only manager run,nonequeued.19 known controller
timeouts unchanged,no new failure;four active original exclusions verified.
Keep MAL4 recommendation and submission449 pending complete primary evidence.
[First replacement results, provenance and remaining timetable](docs/research/2026-10-10-first-replacement-results.md).

October 10, **05:09 Berlin**: **all16 MAL5 science workers are complete**.
Complete panel9 MAL5−v4 gains only−0.0068875747,4/8better,zero missing arms;
one-topology omission can reverse the mean. Combined primary contrast10/16
gains−0.0755001769,6/10better,six failed v4 arms awaiting replacements.
The large gain on two available panel8 pairs must not stand in for the missing six.
MAL5−449 now13/16,mean−0.1945683983,11/13better,three failed controls awaiting
replacements. Primary library contrast remains2/8. All74 completed four-hour
science endpoints and17 separate observer closures validate. Original95:
77complete/4running/14worker failures,nonequeued. All14 replacements and four
long workers run;four active original exclusions verified.19 known controller
timeouts unchanged,no new failure. Keep MAL4 recommendation and submission449.
[Complete panel9 comparison and remaining timetable](docs/research/2026-10-10-mal5-panel9-complete.md).

October 10, **04:47 Berlin**: **MAL5 panel8 is complete versus matching MAL4/449**.
MAL5−MAL4 gains−0.0206646717,6/8better,zero missing/failed arms; omitting one
influential topology reverses the mean. MAL5−449 gains−0.1937527294,7/8better.
Two new MAL5-v4 wins bring that primary contrast to7/16,mean−0.0944902276,
5/7better,nine incomplete. Those two v4 controls previously lost badly to MAL4;
keep the direct comparison distinct from library/search attribution. Primary
v4-versus-MAL4 remains2/8. All71 completed four-hour endpoints and14 separate
observer closures validate. Original95:74complete/7running/14worker failures,
nonequeued. Three MAL5,all four long jobs and all14 replacements run;seven active
original exclusions verified.19 known controller timeouts unchanged,no new failure.
Keep MAL4 recommendation and submission449 while the primary cohorts resolve.
[Complete panel8 comparison and seven primary pairs](docs/research/2026-10-10-mal5-panel8-complete.md).

October 10, **04:32 Berlin**: both eight-hour diagnostic controllers2951815/
2951816 reached their terminal-wait deadlines; their original GPU workers remain
RUNNING on cn208/cn221, estimated finishes around09:05. No new worker failure or
scientific result. Exact failed outcomes and pretimeout witnesses are retained;
premature accounting closures are rejected.19 controller timeouts now comprise
17 x15 and two x16;12 affected x15 workers have validated separate closures.
Both harvest controllers still have no observed failure. Original95 remains
72complete/9running/14worker failures; all14 replacements run,nonequeued.
Nine active original exclusions verified. MAL5-v4 remains5/16; keep MAL4
recommendation and submission449.
[Diagnostic controller failures and separate worker validation](docs/research/2026-10-10-controller-wait-timeouts.md#eight-hour-diagnostic-controllers0432-berlin).

October 10, **03:47 Berlin**: **MAL5-versus-MAL4-v4 now5/16 matched pairs**:
mean+0.0076939158 worse,3/5 better,11 incomplete. New loss+0.1594512721 and
gain−0.0379653414 both use five extra audition batches, costing about32minutes
more search without better rounded audition merit. Expanded search has no
consistent endpoint benefit yet. All five pairs belong to panel9; primary
v4-versus-MAL4 remains2/8, with six missing replacement endpoints. All69 completed
science endpoints validate, including12 separate observer closures after known
controller timeouts. Original95:72 complete/9 running/14 failed,none queued.
Five MAL5,all four long jobs and all14 replacements run. Nine active original
exclusions and unchanged CUDA admission receipts verified; no new failures.
Keep MAL4 recommendation and submission449.
[Five matched pairs, search cost and running timetable](docs/research/2026-10-10-mal5-five-pairs.md).

October 10, **03:02 Berlin**: **MAL5-versus-MAL4-v4 now3/16 matched pairs**:
mean−0.0276721173,2/3 better,13 incomplete. New gains−0.0496213681 and
−0.0796078128 both come from runs with zero extra audition batches; they do not
establish a benefit from expanded search. All three pairs are on panel9; their
exact449 controls await running replacements. Primary v4-versus-MAL4 remains2/8;
the separate panel9 v4-versus449 reference remains5/8. All67 completed science
endpoints validate, including ten separate observer closures after known controller
timeouts; failures remain explicit. Original95:70 complete/11 running/14 failed,
none queued. Seven MAL5,all four long jobs and all14 replacements run; successful
CUDA admissions and11 active original exclusions verified. No new failure. Keep
MAL4 recommendation and submission449.
[Three matched pairs, branch attribution and timetable](docs/research/2026-10-10-mal5-three-pairs.md).

October 10, **02:17 Berlin**: **first MAL5-versus-MAL4-v4 result validated**:
T1032896791@20261015 loses+0.0462128291 (MAL5+0.2278231434, v4+0.1816103144).
One of16 comparisons is complete;15 remain missing/running. All eight original
panel9 v4 arms now complete; five matched exact449 pairs gain−0.2014566193,
3/5 better, with three failed controls awaiting registered replacements. This
different control cannot resolve panel8's2/8 v4-versus-MAL4 warning. Jobs2951790
and2951791 completed0:0 after their known controller timeouts: separate read-only
observer accounting closures and full curve/budget checks pass; controller failures
remain explicit. All59 completed four-hour science endpoints validate. Original95:
62 complete/19 running/14 failed,none queued. Fifteen MAL5 and all four long jobs
run; seven replacements run with successful CUDA admission,seven queue; CPU3
manager runs. All19 active original exclusions verified. No new failure; keep
MAL4 recommendation and submission449.
[First MAL5 comparison, missing batch history and timetable](docs/research/2026-10-10-first-mal5-comparison.md).

October 10, **01:47 Berlin**: **17 original x15 controllers reached their12-hour
terminal-accounting waiting deadline**, but all17 exact Slurm workers still run:
last MAL4-v4 job2951790 and all16 MAL5 jobs2951791–2951806. Queue residence consumed
the controller wait; no new worker failure or cancellation is observed. Preserve
the failed controller outcomes. Local read-only validation now retains pretimeout
identities and can close eventual completed0:0 worker accounting separately, with
full result/curve checks and explicit controller failure. No timed-out worker has
completed yet. Five replacements run with successful CUDA admission; nine remain
queued. All four long workers run. Original95:60 complete/21 running/14 failed,
none queued;21 active original exclusions verified. MAL4 recommendation and
submission449 remain current.
[Cause, retained failures and observation checks](docs/research/2026-10-10-controller-wait-timeouts.md).

October 10, **01:02 Berlin**: fresh panel9 has its first **2/8 matched MAL4-v4
versus exact449** comparisons: −0.4588007455 (T1963535913) and +0.0174339691
(T22491953), mean **−0.2206833882**, 1/2 better. Six pairs remain incomplete:
three control originals failed with replacements queued; three v4 arms still run.
This comparison does not isolate library benefit or resolve panel8's v4-versus-MAL4
warning. MAL5 remains0/16 completed pairs; all16 workers now run. Both eight-hour
diagnostics also run, separately from four-hour performance. Original95 counts:
58 complete/21 running/14 failed/two queued; no new failures. All14 replacements
remain queued; CPU-only manager2952629 runs;23 active original exclusions verified.
Keep MAL4 recommendation and submission449.
[Matched endpoints and missing-arm accounting](docs/research/2026-10-10-v4-panel9-partial.md).

October 9, **22:32 Berlin**: the first **2/8 matched MAL4-v4 versus MAL4**
panel-8 contexts are validated. Both lose: **+0.3821583402** (T321114008) and
**+0.3931899531** (T375474331), mean **+0.3876741466**. Six v4 arms remain
missing after cn213 failures, with registered replacements queued. This partial,
availability-selected cohort warns against assuming library enlargement helps;
it does not decide the full panel. All five surviving original v4 workers completed;
three panel-7 references stay separate. MAL5-versus-v4 remains 0/16 pairs.
Original counts: 48 complete/20 running/14 failed/13 queued; no new failure.
All 14 replacements queued, CPU-only manager2952629 running, 33 active original
exclusions verified. Keep MAL4 recommendation and submission449.
[Matched endpoints and limitations](docs/research/2026-10-09-mal4-v4-partial.md).

October 9, **21:30 Berlin**: fresh panel 8's **MAL4-versus-exact449 comparison is
complete**, all 16 four-hour science receipts validated, eight matched topology/seed
contexts, zero missing/failed arms. MAL4 minus449 **−0.1730880577**, better on 6/8;
mean losses: MAL4 −0.1242037748 and449 +0.0488842830. All one-topology-omission
means favor MAL4 (−0.202524 to −0.107554). Every MAL4 best appears after 235 minutes;
T321114008 improves about 2.576 seconds before the horizon. This additional fresh
panel supports retaining MAL4; v4-versus-MAL4 (0/8 pairs) and MAL5-versus-v4
(0/16) remain incomplete. Original counts: 43 complete/17 running/14 failed/21 queued;
no new failures. Submission449 stays current.
[Full matched panel and receipt identities](docs/research/2026-10-09-mal4-panel8.md).

October 9, **20:23 Berlin**: the human requested immediate submission of the
14 frozen replacements. **All 14 are now submitted and queued**, exact registered
IDs **2952630–2952643**, normal A100 priority, excluding cn213. Each preserves its
original scientific source, package, topology/optimizer seeds and four-hour budget.
CPU-only manager **2952629 runs on cn059** in `v100-galvani`, requesting zero GPUs;
all scientific workers remain in `a100-galvani`. The queued A100 manager 2952572
and queued CPU manager 2952627 were individually verified and cancelled to retain
one dispatch owner. A first CPU-manager submission was rejected for an expired
scheduler dependency; its failed attempt is retained, without a science launch.
Exact saved gate and predecessor receipts now guard admission inside the manager.
Current replacement start forecasts: **Saturday October 10, 07:51–13:28 CEST**;
results approximately **12:01–17:38**, if runtime succeeds. Forecasts are volatile.
MAL4 recommendation and submission449 unchanged.
[Submission receipt and lineage](docs/research/2026-10-09-cn213-recovery.md#fourteen-replacements-submitted-2023-berlin).

October 9, **19:59 Berlin**: CUDA gate **2952571 passed** on cn208, actual
19:44:27–19:44:36, exit 0:0. Retrieved runtime, result and terminal/controller
receipts validate against frozen identity and hashes; JAX sees one A100 GPU.
CPU manager **2952572 remains queued for Priority**, with its dependency satisfied.
Slurm currently estimates **Saturday October 10, 11:09 CEST**; this is volatile.
The **14 replacements remain prepared, without science job IDs**. No new failures.
Original counts: **35 complete,15 running,14 failed,31 queued**. All eight x14
exact449 controls and the MAL5 package validator have completed; no new matched
method comparison is complete. All 33 protected originals still exclude cn213.
MAL4 recommendation and submission449 unchanged.
[Gate receipt and recovery state](docs/research/2026-10-09-cn213-recovery.md#cuda-gate-completed-1959-berlin-observation).

October 9, **18:43 Berlin**: the human explicitly authorized failure recovery.
**14 originals failed on cn213**: eleven x14 MAL4-v4 and three x15 exact449
controls. All have GPU initialization failure, CPU fallback and memory kills;
no saved endpoints. Failed receipts are retained and checked. Allocation cost:
44 GPU-minutes. All **33 still-queued originals now exclude cn213** individually;
normal priority, resources, scientific source and four long horizons are preserved.
A fresh five-minute CUDA gate **2952571** and CPU-only dependent manager
**2952572** are submitted and identity verified. Gate forecast: about **20:52
Berlin Friday**. The manager dispatches **14 prepared replacements** after exact
gate success; science IDs do not yet exist. Each preserves original package,
seeds, source and four-hour budget, with fresh identity and CUDA-only runtime
admission. The old hold question is superseded; do not request or infer a hold.
Original counts: 28 complete,20 running,14 failed,33 queued. Running x14 controls
finish approximately19:12–20:02, MAL4 20:06–21:28, surviving v4 22:22–22:26 Friday.
Remaining original x15 forecasts extend into Sunday; long originals forecast
Sunday evening. These are volatile scheduler estimates. No cancellation, requeue,
priority change, frozen scientific edit, upload or push. MAL4 recommendation and
submission449 unchanged. [Recovery protocol and timetable](docs/research/2026-10-09-cn213-recovery.md).
Exact recovery specs and observer: `.journal/claude-continuation-20261009/recovery/`.

October 9, **17:24 Berlin**: **x13 complete, all 25 jobs successful and fetched.**
Fresh panel 7 (eight topologies, optimizer 20261013): MAL3-v4 minus MAL3-v3
**−0.0546011254**, 5/8 better; one-topology-omission means −0.091320 to −0.005248.
Against exact 449, MAL3-v3 gains −0.0845184386 and MAL3-v4 gains −0.1391195641,
each better on 7/8. All 24 matched four-hour science receipts validate; no missing
or failed arm. The v4 mean gain is concentrated: T981693574 gains −0.400071,
about 92% of the net panel gain. Without it, the mean gain is only −0.005248.
Library enlargement helps this tested MAL3 panel, but its effect on MAL4 remains
pending. Two v4 auditions hit the cap; one loses and one wins, so cap status alone
cannot diagnose endpoint quality. Both MAL3-v4 and MAL4-v4 package run-local
validators completed exit 0, with ZIP/validator identities and terminal hashes checked.
Their independent random-topology losses are not paired performance comparisons.
MAL4 remains the recommendation; submission 449 stays current.
x14:3completed/14 running/16 pending (two controls and validator complete);
x15:validator running/32 science pending; x16/x17:2 pending each. No scheduler failure.
All 95 ledgers and 42 lightweight package/runner hashes reverified.
[Continuation report](docs/research/2026-10-09-claude-continuation.md); local scope,
snapshots and observer: `.journal/claude-continuation-20261009/`.
Four long jobs retain normal priority; long receipts stay outside four-hour aggregates.
No new launches, scheduler changes, upload or push.

October 9, ~14:15 Berlin: long-run diagnostics queued normally (no reprioritisation), root
`r3diag-x16-20261009`: x16 (2951815/16) MAL5X = exhaustive traced audition (4 h of audition,
no early stop, best merit logged per 128-candidate batch; zip d59214b8…, diagnostic only) as
8-h runs on two topologies where MAL stayed shallow (3055352 @20261012, 1421832150
@20261010); x17 (2951817/18) MAL4-v4 12-h harvest on Random(20261016) 286471430, 1563879840
@20261016 (basin depth beyond 4 h, deeper library donors). Queue: 28 running, 69 pending.

October 9, ~13:45 Berlin: **bottleneck diagnosed: audition breadth.** Over 98 MAL-family fresh
runs, an audition best merit < 0.35 always ends deep (22/22, final mean −0.24); ≥ 0.35 ends
deep in 30 % (mean +0.11); 60-min loss predicts the final (Spearman 0.87). Library winners
are not topologically closer to the target (Hamming 14.4 vs 14.8 of 21) but deeper (75 %
of admitted donors < 0 vs 52 % in the library); a few hub donors recur; rotated copies won
4 of 9 MAL4 library slots. Correction: earlier slot-origin counts misparsed
`admitted_natives` as `natives` (B is 16, not 4); recount: near donors still rarely give the
best slot (MA 2/16, MAL 2/42, MAL3 2/22, MAL4 1/16), library best slot MAL4 9/16. Oracle
(best of all our runs per topology): Round 3 −0.19 (10–15 runs/case), fresh −0.06 (2–5 runs):
deep basins exist, finding them in one run is the limit. New variant MAL5
(`lab/structgen/adaptive.py`): MAL4 round, then on a miss further batches of 128 fresh
candidates (unused near donors, corpus ranks 65+) until a candidate < 0.35 or 3600 s of
audition; forced-miss CPU smoke passes (4 extra batches), zip 44b6bd48… static VALID.
Launched x15 (2951775–807): MAL5 on panel 8 (pairs with x14 MAL4-v4), fresh panel 9 =
Random(20261015) 1963535913, 453644889, 426142796, 945456998, 1032896791, 22491953,
1760850142, 1768802637 × 20261015 (449 vs MAL4-v4 vs MAL5), run-local of mal5.zip (front).

October 9, ~13:00 Berlin: **x11 complete; MAL4 leads.** Fresh vs exact 449: MAL4 −0.282 over
16 topologies (13/16, LOO −0.309…−0.253); MAL3 −0.189 over 22 (17/22); MAL v1 −0.168 over
34 (26/34). Paired: MAL4 − MAL3 −0.070 ± 0.054 (n=16, 7 better / 6 worse); MAL4 − MAL v1
−0.115 ± 0.052 (n=16, 9/4); MAL3 − MAL v1 −0.037 ± 0.040 (n=22). Panel 6 (all arms on the
same 8 topologies): MAL v1 −0.152, MAL3 −0.203, MAL4 −0.360. Upload recommendation: MAL4
zip `run_data/structgen-20261008/mal4-v3c4/package.zip` (00c17cac…, run-local exit 0).
Pending: x13 (library v4 with MAL3), x14 (MAL4 + library v4c4).

October 9, ~12:50 Berlin: MAL4 (C4 library + three rungs) on 13 fresh topologies −0.202 vs
exact 449 (10/13); paired MAL4 − MAL3 −0.037 ± 0.057 (n=13, 5 better / 6 worse), MAL4 −
MAL v1 −0.120 ± 0.064; MAL3 − MAL v1 −0.059 ± 0.038 (n=20). On topologies where 449 is
already deep (control < 0.12): MAL v1 +0.022 (n=7), MAL3 +0.054 (n=5), MAL4 −0.061 (n=4,
e.g. 16967307: MAL4 −0.099 where MAL v1/MAL3 lost +0.31); on plateau topologies MAL3 −0.261
(n=17), MAL4 −0.264 (n=9). All audition rounds complete within the cap (MAL3 1524–1784 s,
MAL4 1437–1743 s). Launched x14 (2951683–716): MAL4-v4 (library v4c4: 166 entries, 70
topologies incl. quarter turns of entries ≤ −0.25; zip 9811a0e2…, static VALID) on panel 7
(beside x13) and fresh panel 8 = Random(20261014) 1562310386, 1171731913, 375474331,
1454940269, 1649665822, 321114008, 1733771593, 1034181845 × 20261014 (449 vs MAL4 vs
MAL4-v4); run-local of the v4c4 zip at the front.

October 9, ~10:50 Berlin: panel 5 complete, panel 6 partial. Fresh vs exact 449: MAL v1
−0.149 ± 0.046 over 32 topologies (24/32; median −0.080; per panel 1–6: −0.127, −0.198,
−0.267, −0.110, −0.182, −0.047 on 6/8) — consistent with one true effect ≈ −0.15; the first
−0.197 carried a winner's-curse share. MAL3 −0.194 ± 0.074 over 18 (13/18); paired MAL3 −
MAL v1 −0.052 ± 0.041 (better 8, worse 5, tie 5). Split by the 449 control: on topologies
where 449 is already deep (control < 0.12) MAL v1 +0.022 (n=7), MAL3 +0.054 (n=5); on
plateau topologies MAL v1 −0.197 (n=25), MAL3 −0.289 (n=13): library growth is the lever.
All MAL zips pass `--run-local` (MAL3 cc941079…: exit 0, 119,072 evaluations).
Launched x13 (2951333–58): fresh panel 7 = Random(20261013) 1310678489, 981693574,
415253520, 1234557636, 1887827596, 2058859115, 1956651044, 1515647314 × 20261013: exact
449 vs MAL3 (library v3) vs MAL3-v4 (library v4: 101 entries, 35 topologies, static VALID),
plus run-local of the v4 zip (moved to the front). MAL4 (x11) lands 11:20–12:50.

October 9, ~07:20 Berlin: run-local retries pass: MAL v1 zip (299d7d0d…) exit 0, 124,168
evaluations; MAL4 zip (00c17cac…) exit 0, 134,204 evaluations (x12; each run-local draws
its own random topology, so best losses are not comparable). The earlier MAL v1 SIGBUS was
transient. Upload-ready: MA, MAL v1, MAL v2, MAL4; MAL3 run-local still running. MAL3 on
8 fresh topologies −0.231 vs exact 449 (7/8), paired vs MAL v1 on 7 ≈ +0.01 (no gain).

October 9, ~04:40 Berlin: x9 complete. Fresh panel 4 (prospective for both libraries):
MAL v1 −0.111, MAL v2 −0.134 (6 topologies; v1 loses +0.133 on 752030431). All fresh
topologies: MAL v1 −0.169 over 18 (16/18, LOO −0.186…−0.137), MAL v2 −0.173 over 18 (15/18).
**MAL v2 zip (5417d3cf…) passes the official `--run-local`:** exit 0, 133,970 evaluations,
best feasible −0.269 (x9, 2949815). MAL v1/MAL3/MAL4 run-local retries (x12) running past
the point where v1 crashed; due ~07:20–07:45.

October 9, ~02:45 Berlin: Galvani gives us 20 GPUs (FIFO among our jobs). Run-local retries
x12 (2950788–90) moved to the front of our queue with `scontrol top` (user-allowed,
enable_user_top). Projection: x9 done ~04:10; x12 run-locals ~07:40–08:15; x10 (panel 5,
MAL3) complete ~08:15–09:00; first x11 results ~09:30; x11 (panel 6, MAL4) complete ~17:00.

October 9, ~02:10 Berlin: MAL v2 now −0.138 over 14 fresh topologies (11/14), below MAL v1
(−0.205 over 15): panel 4 pairs so far mal2 −0.062/−0.182/−0.486/+0.015/+0.062. **The
official `--run-local` of the MAL v1 zip (x9, 2949814) died after 389 s with signal 7
(SIGBUS)**; the validator keeps only the output tail, no traceback. The MAL v2 run-local
on the same code was still running after 1 h 50 min and 35+ four-hour MAL arms ran clean
through `lab.submission_clean.arm`, so a node/temp-file fault is likely but not proven.
Retries launched as x12: run-local of mal.zip (2950788), mal3.zip (2950789), mal4.zip
(2950790). No MAL zip is upload-ready until one run-local exits 0.

October 9, ~01:05 Berlin: night schedule x10/x11 launched (70 jobs; queue runs to ~midday).
x9 interim (20/32): MAL v1 fresh −0.205 over 15 topologies (14/15); MAL v2 −0.193 over 10,
paired v2 − v1 +0.018 (gains −0.22/−0.19 on 1251622676/1432657155, loss +0.60 on
1999849204). Audition logs of 33 MAL runs: the 1800 s cap cut rung 2 in 13 runs (3/10 for
v2); best admitted slot came from corpus 24×, library 6× (the largest gains), near donors
3×. New variants (`lab/structgen/variants.py`, tests pass, static VALID, CPU audition
smokes pass): MAL3 = 32 instead of 96 near donors + every library entry auditioned
(library v3: 67 entries, 22 topologies); MAL4 = MAL3 + C4-augmented library (quarter
turns of deep entries are exact symmetries: −0.4434 → −0.4434 at 90°/270°, within 0.01 at
180°; v3c4: 145 entries, 58 topologies) + three-rung audition (20/30/40 steps).
x10 (2950628–57): fresh panel 5 = Random(20261011) 1056243202, 744345666, 1064623205,
725864695, 599004658, 117787757, 85910194, 769116511 × 20261011: 449 vs MAL v1 vs MAL3;
MAL3 on panel 4. x11 (2950703–42): fresh panel 6 = Random(20261012) 873232460, 16967307,
1694500185, 108316487, 3055352, 2085325119, 92636797, 1206648117 × 20261012: 449 vs MAL
v1 vs MAL3 vs MAL4; MAL4 on panel 5. Upload candidate remains MAL v1 until these land.

October 8, ~21:50 Berlin: first-principles pass ([note](docs/research/2026-10-08-first-principles.md)).
Measured: each mirror tuning is exactly 180°-periodic; deep designs park most tunings at
±360° ≡ 0 (mod 180°); ~75 % of deep-design parameters sit at canonical values, and snapping
the remaining tunings destroys them (−0.44 → +2…+8): a deep design is a discrete skeleton
plus a few linewidth-precise operating-point phases. Ranked next: library flywheel,
D4-augmented transfer, operating-point re-lock, finesse continuation. x9 running
(18 running / 14 pending at 21:12, no failures).

October 8, ~19:15 Berlin: **MAL is the new lead.** Complete x5 (single optimizer
seed, vs exact 449 on the same seed): fresh panels 1–3, 12 topologies: MAL −0.197,
11/12 better, leave-one-out −0.216 to −0.151; MA on the same 12 topologies −0.073
(11/12, LOO −0.100 to −0.053). Largest MAL gains 941857851 −0.711, 1999849204 −0.582;
MAL also fixes the strong-N topology 1251622676 (−0.083 where MA lost +0.221). Round 3:
MAL −0.236 (7/8), MA −0.251. Library v1 contained no panel 2/3 endpoints, so panels 2/3
are fully prospective for MAL. Official `--run-local` of the frozen MA zip (f1, 2949189):
exit 0, 135,888 evaluations, best feasible 0.1446. Light-mass causal tests (x8,
2948840/41, timed out at 3 h after 3 and 5 topologies): on real plateau starts both
all-light and HR-only light masses end worse than the unmutated Adam control
(+0.01 to +0.07); light masses are a property of deep basins, not a way into them —
LM/MALM closed. Launched x9 (2949784–815): fresh panel 4 (Random(20261010):
752030431, 500702941, 1421832150, 1720468559, 90581388, 1576346417 × 20261010) exact 449
vs MAL v1 vs MAL v2 (library v2: 58 endpoints, 18 topologies, includes today's deep
MAL/MA endpoints), MAL v2 on panels 1–3, and `--run-local` for both MAL zips (both
static-VALID). Ends ~23:30. Upload decision (MA vs MAL v1/v2) is the user's.

October 8, ~14:30 Berlin: **MA passes the fresh-panel bar.** Fresh panels 1+2 complete
(8 topologies × 2 optimizer seeds vs exact 449): −0.077, 7/8 topologies better,
leave-one-out −0.120 to −0.047. Panel 2 alone −0.081 (4/4: 515617822 −0.081,
627469391 −0.058, 941857851 −0.042, 97400153 −0.143); panel 1 −0.073 (1251622676
+0.222 remains the one loss). Round 3 −0.251 (7/8). MA frozen as the upload candidate
(zip aa6e82b2…, static validator VALID); official `--run-local` launched as f1
(2949189, root `r3diag-f1-20261008`). Replacement still needs the user's approval.
x6/x7 failed (A100 OOM, 18-design batch); fixed with chunking and relaunched as x8
(2948840/41, running). x4 (panel 3) and x5 (MAL) running/pending.

October 8, ~11:00 Berlin: MA on fresh panel 1, 7 of 8 pairs vs x1 exact 449: −0.096
over 4 topologies (3/4 better; 796244237 −0.128, 1431800903 −0.382, 2029672185 −0.098,
1251622676 +0.222 — the strong-N topology, where MA and PTC2 both admit the same 0.328
design); leave-one-out −0.202 to −0.001, so not yet robust. Decision waits for panel 2
(x3, ~12:45–14:00) and panel 3 (x4). MA and MAL zips pass the upstream static validator.
Launched x5 (2948374–93): MAL on Round 3 cases 1–7/9 (official seed) and on all three
fresh panels (first optimizer seed; controls from x1/x3/x4), library v1 = 35 endpoints
from 11 topologies. Light-mass causal tests: x6 (2948394, all masses light/heavy) and
x7 (2948395, only R > 0.99 mirrors to the 0.01 kg floor — deep designs pin exactly
those; making a deep design's masses heavy moves −0.432 to +1.32 before re-optimising).
Targeted smoke of MAL/MALM on the real simulator passed (library 35, own topology 4
excluded, rungs complete). Full CPU runs of the optimizer need >36 GB RAM locally.

October 8, ~09:50 Berlin (structure-generation thread): audition
variants are nearly seed-deterministic (MA case 1 0.189/0.189, case 7 −0.040/−0.041;
PTC2 likewise): second optimizer seeds add little, topologies do. First fresh MA pair:
T2029672185 −0.129. Launched x4 (2948140–53, 2948155–56): exact 449 vs MA on fresh
panel 3 (Random(20261009).randint(1, 2**31−1): 1432657155, 1999849204, 1678688902,
428918064 × 20261009/21261012), controls reusable for new arms. Literature and
mechanism checks ([review](docs/research/2026-10-08-literature.md)): Urania zoo
designs map exactly onto our UIFO (`lab/structgen/zoo.py`) but score only −0.137 on our
metric — closed. Across 329 retained endpoints, deep designs use many more sub-0.1 kg
mirrors (within-topology Spearman with loss −0.50 in all 8 tested topologies), more
R > 0.999 mirrors and more laser power (energetic quantum limit / ponderomotive
mechanism). New variant MAL (MA + library of our own deep endpoints in the charged
audition, own topology excluded; `lab/structgen/`), tests pass, N/MA builds
byte-identical.

October 8, ~08:50 Berlin: MA official seed, 6 of 8 Round 3 cases vs fresh exact 449:
−0.250 (case 2 −0.684, case 3 −0.317, case 5 −0.277, case 7 −0.333, case 9 −0.016;
case 6 +0.131, the smallest strong-N loss of any variant). Launched x3 (16 jobs):
second prospective panel, exact 449 vs MA on four new topology seeds drawn from
Random(20261008) without generating them (627469391, 97400153, 941857851, 515617822)
× optimizer seeds 20261008/21261011, ~12:45. Decision gate: MA on the first fresh
panel (x2, ~11:20).

October 8, ~08:30 Berlin: PTC2 Round 3 panel complete (8 cases × 2 seeds vs fresh
exact 449): −0.151, 7/8 cases better (case 4 −0.479, case 5 −0.409; case 6 +0.085).
Prospective panel complete (4 fresh topologies × 2 optimizer seeds): PTC2 − 449 =
+0.012 (449 0.252, PTC2 0.263; per topology +0.199/−0.067/−0.044/−0.042;
leave-one-out −0.05 to +0.04). PTC2 fails the prospective bar: the Round 3 gain
does not transfer; it loses where plain N finds a strong basin (topology 1251622676,
like case 6). Keep 449. Remaining candidate MA (p4 ~09:15, x2 incl. the same four
prospective topologies ~11:15).

October 8, ~05:15 Berlin: PTC2 official seed, 7 of 8 cases vs fresh exact 449:
−0.157 case-weighted (case 4 −0.439, case 7 −0.332, case 5 −0.308, case 3 −0.194;
case 1 +0.100, case 9 +0.091). Launched x2 (16 jobs): MA second seed on cases 1–7/9
and MA on the four prospective topologies × 2 optimizer seeds, using lanes that free
up 05:45–07:00; all running work ends by ~11:15.

October 8, ~05:00 Berlin: PT full panel complete (p1+p2: 8 Round 3 cases × 2 seeds,
seed-matched vs fresh exact 449, A100): case-weighted −0.075 (449 0.222 → PT 0.147),
5/8 cases better, leave-one-case-out −0.04 to −0.11; per case 1 +0.107, 2 −0.240,
3 −0.106, 4 −0.099, 5 −0.340, 6 +0.194, 7 +0.125, 9 −0.239. PT loses where N's own
chains are strong (1/6/7). N's own repeat variance is larger than assumed (case 1:
0.090 vs 0.298). PT meets the 0.02 development bar but has no prospective run; x1
tests PTC2 prospectively; MA (p4) targets the losses.

October 8, ~03:30 Berlin: p1 complete (24 × 4 h, A100, seed-matched vs fresh exact
449): PT −0.123 case-weighted over cases 3/5/6/9 (6/8 pairs better; leave-one-case-
out −0.05 to −0.23); PTC −0.114 (case 5 −0.47, ≈0 without it). Both lose ≈ +0.19 on
case 6, where N's own chains are best. Pending: p2 (PT cases 1/2/4/7), p3/x1 (PTC2),
prospective panel, p4 (MA). Running through ~09:45.

October 8, ~02:30 Berlin: matched p1 pairs vs fresh exact 449 so far: PT −0.096 over
4 cases (3: −0.087, 5: −0.297/−0.382, 9: −0.148, 6: +0.189), PTC −0.003 over 2 (5:
−0.454, 6: +0.449). Case 6 with the official seed: 449 −0.311 keeps its basin and
eight fixed native slots are not enough. Launched p4 (8 jobs, official seed, cases
1–7/9): MA merit admission — N's 16 screened chains join the audition (96 near + 64
corpus), equal bursts, best 16 admitted with ≥ 4 natives guaranteed.

October 8, ~00:45 Berlin: x1 launched (24 jobs, root `r3diag-x1-20261008`) to use
lanes freed after p1: PTC2 second optimizer seed on Round 3 cases 1–7/9 (8), and the
external review's prospective panel, exact 449 vs PTC2 on four fresh topologies
(796244237, 1251622676, 1431800903, 2029672185) × optimizer seeds 20261007/21261010
(16). Runner now records `key_phases` (selection lines). Expected through ~08:00–09:30.
First p1 results: PT case 5 −0.032, PT case 9 −0.068 (449 seed 2: 0.411), PTC case 6
seed 2 −0.276 (native basin kept).

October 8, ~00:15 Berlin: N-SH2 (s2) complete, 8 cases, 4 h: mean loss 0.055 vs
same-A100 N 0.254 (−0.199; leave-one-out −0.11 to −0.29), 6/8 better; case 2 −0.432
(rank 2 there: −0.447), case 4 −0.134; case 6 still loses N's basin (+0.473). Launched
p3 PTC2 (8 jobs, cases 1–7/9, official seed): N-SH2's audition (96 near + 64 of 4096
corpus, 160 → 48) for chains 9–16 with 8 native N chains protected; compared with the
fresh 449 controls from p1/p2.

October 7, ~23:30 Berlin: N-SH (s1) complete, 8 cases, 4 h, vs same-A100 N (older
runs, seed-averaged): mean −0.094, 6/8 better; case 3 −0.032 (N 0.365), case 5
−0.033 (N 0.407), case 9 0.212 (N 0.401); losses case 1 +0.081 and case 6 +0.473
(N-SH loses N's donor basin there: dropping the native screen is risky). Without case
6: −0.176 over 7. Not a submission yet: no same-time 449 control. Launched p2
(2947807–22): exact-449 control vs PT on cases 1/2/4/7 × 2 seeds, completing the
eight-case PT panel with p1. Running: s2 (to ~00:05), p1 (to ~03:20), p2 (to ~04:30).

October 7, ~21:15 Berlin: external review (ChatGPT Pro) incorporated. Fixed the
`make audit` failure (449 manifest lacked `source_path`/`requirements_path`); audit
valid. Narrowed claims: G2 used compressed-N prefixes, not native four-hour prefixes;
start probes show coverage limits, not that exact N discarded the winners. Launched
p1 (2947279–302, 24 × 4 h): exact-449 control vs protected tournament PT (8 native N
chains + 8 from a charged 96-donor audition) vs PTC (plus corpus donors), Round 3
cases 3/5/6/9 × 2 seeds. s1/s2 (N-SH/N-SH2) still running.

October 7, ~20:30 Berlin: start-selection probes complete. N's initial-loss screen
discards its best starts, and corpus designs from unrelated topologies transfer
better than N's nearest donors: best of both pools reaches mean 0.330 after only 200
Adam steps on cases 1/3/5/6/9 (N's own 16: 0.538; N 4 h A100: 0.394). Running 4-hour
tests of two submittable variants: N-SH (s1, 2947221–28, successive halving over all
96 donors) and N-SH2 (s2, 2947256–63, plus the 64 best of a 4096-design corpus
screen), cases 1–7 and 9. [Basin-start findings](docs/research/2026-10-07-basin-starts.md).

October 7, 18:20 Berlin: Task 0 done up to upload. `lab/submission_clean/build.py`
builds N366 as one regular `submission.py` (no runtime exec, documented Objective
only, no donor `UIFOProblem` fallback; zip sha256 `083b0acb…72b6b6`). Upstream static
validator: VALID, 0 warnings; official `--run-local` on GPU (job 2947157): exit 0,
2592 evaluations. Bitwise equivalence with the original archive on Round 3 case 1:
first 1040 evaluations (the whole donor screen) identical, then timing-driven
divergence in the 3rd–4th digit. Uploaded by the user as Codabench submission 449
(18:24, status "Submitting"; now the scored entry, superseding 366) ([receipt](run_data/final-clean-20261007/upload-preparation.json)). Running: start-
potential probes 2947159–63 (128 N starts × 200 Adam steps, cases 1/3/5/6/9).

October 7, ~17:30 Berlin: G1, G2 and the restart portfolio are complete and retained
(`run_data/geometry-20261007/raw/`, `run_data/r3diag-20261006/raw/r3diag-w8-20261007/`).
G1: no single-coordinate global move or squeezer reroute gains more than 0.0096 on
any of 8 cases (threshold 0.05); squeezing never helps, even in case 6. G2: Grok's
bets 1–3 (HVP Newton, linewidth steps, power-wall projection) each gain 0.000–0.016
after the 15-min N phase while the paired Adam control gains 0.03–0.08; none reaches
+0.2 at 60 min, so all three are closed. Portfolio: mean −0.011 vs single 4-hour N,
a wash; closed. Nothing of ours is running. Keep N366.
[Findings §4–7](docs/research/2026-10-07-geometry-findings.md).

October 7, 15:45 Berlin: user-approved G2 launched: Grok's not-yet-covered bets 1–3
as 60-minute arms on Round 3 cases 1/3/5/9, 16 jobs (2947047–62), root
`/mnt/lustre/work/gehler/gfh527/learn2design/r3diag-g2-20261007` (141 staged files
hash-verified), limit 1:30. Each arm runs N unchanged for 15 min (same seed), then on
N's 8 best chains: `newton` (HVP Newton-CG trust region), `linewidth` (Hutchinson
diagonal curvature sets per-coordinate step radii), `pwall` (Adam projected onto the
power limit by laser rescaling) or `adam` (paired control). Code
`lab/geometry/second_phase.py`, `geo_arm.py`; local real-Objective check passed.
Kill rule: arm not clearly below the `adam` control and still above +0.2 at 60 min.
G1 (2947029–36) all running since 15:28–15:37; old jobs 2905013/14 cancelled by the user.

October 7, 15:15 Berlin: user-approved G1 launched: 8 one-GPU coordinate-scan and
squeezer-routing jobs (2947029–36) at the retained 4-hour N designs of Round 3 cases
1–7 and 9 (`lab/geometry/coord_scan.py`, kind `cscan`), root
`/mnt/lustre/work/gehler/gfh527/learn2design/r3diag-g1-20261007` (131 staged files
hash-verified), time limit 2:30. Queued on priority; Slurm start estimates 16:40–18:00,
expected finish ~18:00–19:30 Berlin. Decision rule in the
[findings](docs/research/2026-10-07-geometry-findings.md). Portfolio 2946626–29
running normally (100 % GPU), ending ~16:45–17:00.

October 7, 15:20 Berlin: local geometry probes (CPU only, no cloud) at four 4-hour
N endpoints: saddles with Hessian eigenvalues up to 1e13, but verified local moves
gain at most 0.005, and power-limit projection gains nothing, so curvature/boundary
refinement cannot close the gap. Most N runs end on one flat +0.45 per-band plateau;
good designs are ~1.0 lower above 190 Hz. D4 donor symmetry closed offline. Proposed,
not launched: G1 one-coordinate global scans plus a squeezer-routing oracle (5 A100
jobs). [Findings and plan](docs/research/2026-10-07-geometry-findings.md).

October 7, 13:45 Berlin: all 32 four-hour A100 replays retained and reviewed
(`run_data/r3diag-20261006/raw/`, hash-verified). Over 8 Round 3 cases neither
sqzloose (+0.052, 3/8) nor loose (+0.064, 4/8) beats N; N's seed repeats agree
within 0.02 while the variants scatter up to 0.24. NLS and the Codex layout lanes
are closed. Keep N366. Running: N.4 portfolio 2946626–29 until ~17:15.
[Review](docs/research/2026-10-06-strategic-review.md).

October 7, 12:50 Berlin: portfolio qualification 2946009 actually succeeded (both
segments ran), but the dispatcher gate wrongly required each segment to set a new
global best, so w7 was never submitted. Per-segment best now uses its own time
window (`lab/nls/portfolio.py`, tested). Four 4-hour N.4 portfolio runs submitted
as w9 (2946626–29, cases 1/3/5/9). Completed: w6 (8), w8 N.s1 (4), w8 sqzloose.s1
cases 1/3, NLS lane, Codex lanes. Running until ~13:20: w8 loose 2/4/6/7 and
sqzloose.s1 5/9. Design-space geometry direction recorded in the strategic review.

October 7, ~08:15 Berlin: twelve more user-requested 4-hour runs queued in root
`r3diag-w8-20261007`: second-seed N (2946022–25) and sqzloose (2946026–29) on cases
1/3/5/9 to measure same-hardware seed noise, and `loose` on cases 2/4/6/7
(2946030–33). Portfolio runs (`r3diag-w4-20261006/tasks/w7-*`) are submitted by an
on-cluster dispatcher only if qualification 2946009 passes.

October 7, ~08:00 Berlin: all 12 overnight 4-hour runs completed. Paired A100:
sqzloose beats N on 3/4 (mean −0.08), but an angle oracle shows no squeezer couples
to the detector in those designs, so the gain is not squeezing (likely unfreezing).
Running: `loose` 4 h on cases 1/3/5/9 (2946001/03/05/08), N A100 controls on cases
2/4/6/7 (2946002/04/06/07); restart-portfolio qualification 2946009 queued.
Details: `docs/research/2026-10-06-strategic-review.md`.

October 6, 23:20 Berlin: four user-approved 4-hour **sqzloose** runs (N with
squeezing pinned at 10 dB and saturated coordinates unfrozen) on Round 3 cases
1/3/5/9, jobs 2945823–2945826, all running; expected finish ~03:30. Added 23:35:
matched A100 N controls on cases 1/3/5/9 (2945832/34/36/39) and sqzloose on
new cases 2/4/6/7 (2945833/35/37/38); two were queued at submission. Compare with
official N finals 0.332/0.343/0.410/−0.198 (H100; A100 runs get fewer steps).
Separate root `/mnt/lustre/work/gehler/gfh527/learn2design/r3diag-w4-20261006`
keeps the running NLS lane's source untouched. NLS case-1 screen: 0.428, with
structural moves accepted no more often than the no-move control.

October 6, 22:00 Berlin: one additional user-approved Galvani lane, **NLS**
(job 2945747, controller-verified, running). NLS runs N's unchanged code for part
of the scored clock, then a structural iterated local search on the eight best
chains: squeezer to 10 dB with an eight-angle scan, mirror open/close flips,
perturbations, and a no-move control, each followed by short Adam and accepted
only if better. Schedule: one-hour screens at splits 0.4 and 0.15 on Round 3
cases 1/3/5/9, then the better split's longest arm (4h, else 3h/2h) on case 9,
all ending before October 7 12:00 Berlin. Qualification 2945734 passed (case 1:
N phase 0.558, then 0.470 after four minutes of ILS). Root
`/mnt/lustre/work/gehler/gfh527/learn2design/r3diag-20261006/tasks/l1-nls-lane`;
code `lab/nls/`; review `docs/research/2026-10-06-strategic-review.md`.

October 6, 20:58 Berlin operational update: original W4 completed and remotely
validated. GADEmanager2944159/GPU2944161 were cancelled at the user's explicit
request; remote raw remain preserved. MTB2945027 continues. Corrected independent
layout-search allocations were dispatched: fresh-adam2945704, fresh-qn2945705,
layout-adam2945706, layout-qn2945707. The first three started20:45:55; the fourth
started20:49:55. Current concurrency is five running GPUs.
All four150-second qualifications validated with zero invalid-gradient rows;
all four first screens started. Infrastructure2945703 completed0:0.
The four lanes cross fresh/layout initialization with bounded Adam/L-BFGS-B;
each schedules four one-hour public Round3 screens and two complete four-hour
arms. CutoffOctober7 12:00Berlin. With explicit approval, initial jobs2945697–2945700
were cancelled and their records retained. Frozen-v3 repairs clock admission,
keeps derivative paths inside physical bounds and rejects qualifications with
mostly unusable gradients. All2295tests, artifact/doctor/campaign/compilation
checks pass. Earlier frozen sources are preserved. Three original qualifications
replayed their endpoints, but fresh-adam recorded1325invalid gradients among1368
evaluations; numerical validity did not establish productive search.
[Protocol and reasoning correction](docs/research/2026-10-06-layout-overnight.md),
source/identity receipts under `run_data/layout-20261006/`.
Claude's diagnostic jobs completed; retained raw are under
`run_data/r3diag-20261006/results/`. Pinned squeezing alone gives small gains;
squeezing plus loose routing improves selected case9 but worsens case3.
Those results motivate structural search without establishing a universal cause.
N366 is unchanged. GADE ended by authorized cancellation, not completion of its
nine-case schedule. The dated status below records
earlier observations, not the current number of running allocations.

Updated October6, 2026 at13:00Berlin after the independent seven-persona review. Our competitive
standing regressed from10th/60 in Round2 to17th/67 in Round3. Mean loss changed
from0.178575800 to0.179214134; disjoint topology seeds prevent a causal method-
regression claim, but do not erase worse rank. On common Round3 cases, own mean
trails rank10 by0.243292787; every one-case omission preserves that deficit.
The winner mean is−0.540301049. Reported evaluation counts do not identify methods.

[Seven-persona discussion and recommendations](docs/research/review-20261006/synthesis.md)
reconcile optics, numerics, statistics, runtime, history, compute and contrarian
reviews. [Detailed personas](docs/research/review-20261006/reviewer-charters.md) are
explicitly fictional disciplinary lenses. [Official Round3 review](docs/research/review-20261006/round3-review.md)
verifies all409 published files,67 participants,670 runs and4020 checkpoints at
upstream1dc4d6e7d0ff656555f48bcf3c22a4d284779386. Intermediate checkpoints are
mostly conservative bounds, not exact anytime histories. The organizer-repaired
executed module is unavailable; preserve its provenance separately from N366.
For the final round, include an ordinary final module and only the supplied
Objective's documented interface. Submission N366 remains unchanged.

Original60/64 full arms are locally retained; W4 has12/16. Fresh W4L3 endpoints
N0.1927105024721141/SGR0.2731042268040555/NP0.36214678490107355 favor N.
All four newly retained full endpoints pass isolated own-frozen EXACT local replay
and hash-verified retention. W4L2 repeat SGR0.16525822442585417 is complete; its
matched N repeat is unfinished, so no repeated-pair delta is imputed. W4L1 repeat SGR0.1671699578500521 loses narrowly to
N0.16240131661957008. Original W4 remains RUNNING in exact observations;
GADE has3/9 complete full arms retained and its next arm remains unfinished.
GADE raw scoring is exact; independent local bitwise method replay remains
unvalidated. No imputation or full campaign mean is made.
[Fresh W4SG/NP retention](run_data/october3-20261003/retention-20261006T1038/receipt.json),
[N retention](run_data/october3-20261003/retention-20261006T1042/receipt.json),
[SGR repeat retention](run_data/october3-20261003/retention-20261006T1050/receipt.json).

The corrected MTB additional lane has a frozen four-case plan L1,L2,L3,W2L3,
separate public-only module, productive600-second qualification and four complete
14400-second horizons. Earlier losing QN already had several safeguards; the new
hypothesis is the whole batched continuation/recovery policy, not curvature efficacy.
[Protocol](docs/research/review-20261006/sixth-lane-protocol.md),
[launch preparation/state](docs/research/review-20261006/sixth-lane-launch.md).
One extra GPU and69840GPU-second total cap; retention endsOctober7 20:00Berlin.
Durable CPUmanager2945017 and GPU2945027 areRUNNING. Infrastructure2945019
completed0:0 using13GPU seconds. MTB-Q scored-started12:57:22Berlin; productive
qualification is underway and unvalidated. Four full science arms remain unstarted. Actualmanagerlifetime
tightens latestcompleteGPUstart toOctober6 23:25:02Berlin andsciencefinish to
October7 18:45:02. Retention20:00 remains unchanged. Queueacceptance does not establish
GPUavailability or qualification. All2276tests/3expectedwarnings andartifact,doctor,
27campaigngraph,compilation anddiff checks pass.
Original W4/GADE budgets and frozen sources are unchanged. All15 older source
bundles and N366 rehash unchanged; both new preparations and unfinished draft
remain preserved. The human-deleted heartbeat remains off.

[Updated eight-page Overview](docs/research/review-20261006/overview.pdf)
and[four-page living paper](technical_report/main.pdf) include Round3, verified
complete histories and explicit lane status as of their12:49 observation.
Fresh13:00 observers confirm original W4, GADE and MTB managers/GPU jobs running.
Stage dispatch, validation and failure stops run on-cluster without an open SSH
connection. Local downloads and off-cluster retention remain separate work.
[Research guide](docs/agents/research-approach.md) contains supported active lessons;
old dated sections below remain historical records with their original dates.

## Earlier GADE milestone: two full results retained at October 6, 07:05 Berlin

GADE-S2 loss **2.026586007193709** loses to matched historical N **0.3959430272077731**,
SGR **0.3848623296759931** and NP **-0.029275408001528485** on selected W1L2.
GADE-minus-N is **+1.630642979985936**. S1 remains3.165057931772409 and loses its three anchors.
Two of nine full candidate arms are retained; no nine-case mean or population
ranking/component causality is established. Known outcomes, initializer differences
and allocation dates limit comparison.
[Second full result and evidence](docs/research/review-20261003/gradient-de-second-results-20261006.md).

Remote frozen method validation passes. Own frozen raw scoring exactly reconstructs
both endpoints; strict isolated local bitwise method replay remains unvalidated.
No tolerance replaces the frozen exact gate. Fresh S2 retention verifies
2946files/308763537bytes, including2909completed science/driver files.
Own runtime replay passes Q/S1/S2/S3 actual environments/source clocks/entry0;
all114source files and every earlier snapshot remain preserved. Zero Objective calls.

Manager2944159/GPU2944161 RUNNING;infra2944160 COMPLETED0:0/10GPU seconds.
S2 actualreturnOctober6 06:34:34.727312Berlin; S3 actualscoredstart06:38:25.636441.
Projected fullhorizon10:38:25.636441 precedes actualreturn/validation. S4–S9unstarted;
lane bill open. GPUhardendOctober7 16:54:15Berlin; supervisor18:08:23.457545;
absolute science/retention19:15/20:00 unchanged. Monitoring stays ACTIVE independently
for GADE and original W4. No retry/replacement/cancel/truncation/extension/newspend.
Prior2226tests/3expectedwarnings/161.63seconds audit remains unchanged.
[Fresh preservation audit](run_data/gade-20261005/second-science-preservation-20261006T0510.json)
verifies15source bundles,56snapshots, exact raw curves and artifact/doctor/26graph/compile/diff checks.

The [refreshed Overview](run_data/overview-20261006T0835/index.html) includes
239complete local histories across53bases, allW1–W3/complete repeat pairs,
seven W4arms, including two complete initial panels and an unfinished repeat pair and GADE-S1/S2 with explicit remote/local replay status.
Every previous Overview file remains hash-preserved.
[PDF](run_data/overview-20261006T0835/Learn2Design-overview-20261006.pdf),
[verification](run_data/overview-20261006T0835/verification.json).

## October6 original W4: seven full arms retained

W4L1 initial N0.15987668656403003/SGR0.24972503922265973/NP0.28581885735184315
favors N. W4L2 N0.15738892774954613/SGR0.04125033574110765/NP0.09719370163261597
favors SGR. All six initial arms plus separate N L1repeat0.16240131661957008
complete14400scored seconds and EXACT isolated own-frozen replay. Original55/64,
W4seven/16; two of four planned initial topologies complete. The matched SGR
repeat remains unfinished. No imputation, population ranking or component causality.
[Current panels, ongoing runs and retention](docs/research/review-20261003/overnight-update-20261006.md).
[Morning preservation audit](run_data/october3-20261003/overnight-preservation-20261006T0638.json).

New13science/driver files7318077bytes bring W4 science to107files103304017bytes;
all158source files and prior snapshots preserved. Fresh72runtime/control files
pass16actual environments and15entry0 clocks. SGR/NP L3 actualscoredstarts
08:29:21.518137/08:31:06.908292Berlin; N L3 preparing without scored clock.
Seven full raw curves reconstruct exactly with zero Objective calls.
All20completed original SGR science arms accepted0; this is not causality.

Manager2937161/all4lanes2944277/78/79/80 RUNNING; infra2944275COMPLETED0:0/10GPU.
All five qualifications retained EXACT. Source/nonces/ownership/accounting pass;
W1–W3 closed716991GPU seconds; running W4 bill open. All completed remotely
validated stages in the fresh original/GADE observations are downloaded and
hash-verified. Running science and final allocation records remain pending;
GADE local bitwise method closure remains unvalidated. Original science/retention
October7 23:14:59/23:59:59 unchanged; monitoring independently ACTIVE for GADE.
[Historical first panel](docs/research/review-20261003/wave4-first-results.md),
[historical second-panel progress](docs/research/review-20261003/wave4-second-progress.md),
[historical startup qualifications](docs/research/review-20261003/wave4-startup.md).

## October5 GHB fifth lane: failed qualification, evidence retained

The approved independent gradient-guided basin-hopping pilot launched once.
Manager2941250 and GPU2941259 ended FAILED1:0; infrastructure2941252 completed0:0.
GHB-Q scored-started09:54:34.325343Berlin, then failed in its first value batch.
JAX returned a read-only feasibility array; the method tried to modify that array
in place. This is an implementation failure, not evidence about four-hour quality.
No full science arm started. Actual use209GPU seconds:200lane+9infrastructure.

Own failed source654d46e45164cfd59e4d5603b66444f2e00c5c18fcd97aca021da6ecfff50636
and package8604f6ac53837d98bddfd250e3034d0eb5c5e0a319592c36bb43e4f4b2d3f7e9
remain immutable in frozen-v3/retained-v3,95source files. Earlier two unlaunched
preparations and the28-file startup snapshot remain preserved. Fresh failure
retention verifies51result/allocation/launch files355259bytes, exact terminal
identity/accounting/runtime checks and expected own-frozen qualification rejection.
Partial raw has8admitted values/4feasible,1.689scored seconds; never use as full endpoint.
Own isolated partial raw replay makes zero additional Objective calls.

The local repair copies the public feasibility array before combining masks.
A regression reproduces the old error and passes after repair. All2177repository
tests pass with3expected fixture warnings in151.60seconds. The corrected ZIP is
prepared; a separate GHB2 replacement proposal remains authorizationFALSE and
unsubmitted. It keeps the same three full14400-second arms,600-second own
qualification, original deadlines and one extraGPU. Maximum new53040 plus prior
209 equals53249GPU seconds, below the human54000ceiling. No automatic replacement.
The unapproved proposal’s October5 16:30Berlin latest-start window has now expired;
its package/proposal remain preserved and unsubmitted. No late launch or extension.
[Window reconciliation](run_data/ghb-20261005/relaunch-window-expired-20261005T1457.json).
OriginalW3manager/all4lanes RUNNING at10:08Berlin;W4managerPENDING;40/64full arms unchanged.
Heartbeat stays ACTIVE for the original campaign; PBS/F5 are closed.
[Pilot design and failure](docs/research/review-20261003/gradient-hop-pilot-20261005.md).
[Failed-run retention](run_data/ghb-20261005/failure-retention-receipt-20261005T0810.json),
[repaired-package checks](run_data/ghb-20261005/repaired-package-check-20261005T0812.json),
[unapproved replacement proposal](run_data/ghb-20261005/relaunch-proposal-20261005T0812.json).

## October 5 original W3: complete and retained

All16 full14400-second science arms and five separate qualifications reproduce
EXACTLY in isolated own-frozen replay. Original progress is **48/64**, W3 **16/16**.
Manager2937160, infra2940437 and all4 GPU lanes2940438/39/40/41 are
COMPLETED0:0 at16:48:05Berlin. W3 manager ended16:47:52Berlin.
W3 initial means N0.20396854608770004, SGR0.14584689403397844,
NP0.19387169190537487 favor SGR descriptively; NP wins two initial cases.
Both separate repeat pairs favor SGR. Complete two-topology two-seed means
N0.18203265144653696/SGR−0.02644521683726578 favor SGR; W3L1 alone still favors N.
No population ranking or component causality follows. NP has no repeat.
All18 completed W1–W3 SGR science arms accepted0; the new W3L4 SGR arm
executed4 physical trials. Preserve full horizons.
New science14+46 files hash-match; runtime83 files and21 actual A100/4CPU/
32GiB-request environment/source-clock/entry0 checks pass. Terminal184 files,
exact accounting, own drivers and frozen W3 predecessor gate pass with no failed lanes.
All prior snapshots and158 source files stay preserved.16 complete curves are exact.
W3 actual239036GPU seconds; W1/W2/W3 closed total716991GPU seconds
under original1120560 ceiling. W4manager2937161 remains PENDING eligible
October6midnightBerlin; no W4GPU IDs. Own infrastructure/qualifications remain required.
Original cutoffOctober7 23:59:59Berlin and all original authority unchanged.
[Current W3 results and retained closure](docs/research/review-20261003/wave3-results.md).
[Fresh preservation audit](run_data/october3-20261003/wave3-final-preservation-20261005T1452.json).

## October5 PBS: closed and retained

Both full14400-second PBS selected historical contexts reproduce EXACTLY under
own frozen remote/local validation. S1 W2L3 endpoint0.44493178357691315 and S2
W2L4 endpoint0.5494785409535149 lose all3 matching N/SGR/NP anchors on each case.
Selected cases and different allocation dates establish no population ranking
or component causality. Recorded32267/27302 accepted merit moves are not distinct
feasible endpoint gains; each has72 exact transitions,0gradients/0donor renewals.
Renewal remains unexercised. Best0.898/10.261seconds before horizon; preserve full horizons.
S2 actualreturnOctober5 05:40:21.882019Berlin. Manager2940345,infra2940347 and
GPU2940348 all COMPLETED0:0; GPU ended05:40:27,manager05:40:30.
Actual29698GPU seconds=8.249444GPUh including10 infrastructure, within own36240cap
and human15hceiling. Own terminal/driver/runtime/accounting and source/nonce/ownership
checks pass. Two science snapshots172files,qualification78 and terminal55 include
290unique own evidence files;92ownsourcefiles preserved. Eight complete matched
curves reproduce exact contexts/endpoints with0newObjectivecalls. All prior sources,
failed/expired bundles and submitted366ZIP remain hash-verified.
Source48ff85be6c85c63d7ea37a29cc5967095042f2ba18f533599d66d14c14f6c249 and
package244d9cf73d368e9c12569be802f021ea6a428ca9de98b79a378dd9c8c946f629 unchanged.
Science and local retention closed before08:15/09:00; no authority extension.
[Complete results, comparisons, mechanisms and retained closure](docs/research/review-20261003/block-basin-results-20261005.md).
[Full closure audit](run_data/pbs-20261004/final-audit-20261005T0410.json).
2169 tests pass, three expected fixture warnings in157.42seconds; artifact,
doctor,24-campaign graph,source/evidence/submission hashes and all eight curves pass.
OriginalW3all4lanes/manager RUNNING,W4 PENDING; heartbeat stays ACTIVE through
original terminal retained closure. No new scheduler submission or source edit.

## October 4 observations: W2 complete and retained

All six W2 jobs are COMPLETED0:0. All16 full14400-second science arms and
five qualifications reproduce locally under their own frozen validator.
Original32of64 full arms are validated and retained. W2 used238887GPU seconds
(66.3575GPU hours); W1+W2 used477955seconds (132.765278GPU hours).
SGR wins W2L4; NP leads the complete four-topology initial mean, influenced
by L3. Omitting L3 favors SGR. Both separate W2 repeat pairs favor N.
Keep initial, repeat-only and two-seed subset summaries separate; NP has no repeat.
All12 completed SGR science arms across W1/W2 accepted zero proposals.
Exact terminal/runtime/result/driver and own frozen W2 predecessor checks pass.
W3 has started; W4 remains PENDING. Future admission remains conditional; see W3 startup above.
FIFTH3 is now closed: all three jobs COMPLETED0:0, three full science arms
and qualification exactly own-frozen validated and retained. H10 endpoint
0.3310533034481628 has no matching baseline. Actual repaired pilot use44872GPU
seconds; cumulative pilot45743seconds including the first failed871.
[Complete F5 results and retention](docs/research/review-20261003/fifth-lane-results-20261004.md).
Sources, schedules, ceilings and submission366 are unchanged; monitoring is active.
[Complete W2 science, accounting and retained evidence](docs/research/review-20261003/wave2-results.md).
[Full W2 audit](run_data/october3-20261003/wave2-audit-20261004T1544.json):2149 passed,
three expected fixture warnings; source, hash,16-curve, artifact and runtime checks pass.

## October 4 fifth-lane repaired relaunch: closed and retained

The human explicitly approved fixing the validator and starting a fresh fifth
lane now. FIFTH3-20261004 is frozen in `run_data/fifth-20261004/frozen-v1`, source
7f0b72f0dc7c24ba6c74573bcb70e4a15aab10631b35bf82696706af305a7dba,
authorization TRUE. Its remote root is
`/mnt/lustre/work/gehler/gfh527/learn2design/fifth3-20261004`.
The same F5 ZIP and three full four-hour cases remain unchanged. The repaired
validator reproduces the old qualification in isolation:100 trials,8 improving
feasible children and4 verified native continuations, with zero new Objective
calls. All130 focused method/validator/campaign/controller checks and2,149 repository
tests pass, with three expected fixture warnings.
Live exact Galvani target, dependencies, capacity and source checks pass.
Manager2939342 and GPU2939344 COMPLETED0:0; own infrastructure2939343 COMPLETED0:0 in10 GPU
seconds and validated before GPU2939344 started October4 07:41:39 Berlin.
The immutable ledgers and actual scheduler ownership/source/nonces match.
F5-S1 and F5-S2 pass own remote frozen validation and exact isolated local
replay at full 14400-second horizons: 0.24897519631742412 and
0.41073863382079284. Each loses to all three matching historical anchors on
its selected W1L1/W1L2 topology/base/optimizer context. Sources and allocation
dates differ. Two selected contexts do not establish population ranking or
component causality; H10 has no matching baseline.
All three full science arms and the separate qualification reproduce exactly
under their own frozen validator. F5-S3 H10, topology143798382/optimizer503003,
finished at0.3310533034481628; no matching baseline exists. Each full case
records100 direct trials,64 archive evaluations,8 new parent-improving feasible
insertions,0 archive clones and4 verified age-one updates. Mechanism execution
does not establish endpoint benefit or component causality.
Three science snapshots hash-verify87 result/driver files; qualification29 files
and terminal60 allocation files include prior overlaps. Nine complete curves
reproduce exact endpoints, with zero new Objective calls. All90 own source files
remain verified. Actual S3 return20:09:15.120186 Berlin; best52.990114seconds
before horizon. GPU2939344 ended20:09:21, manager2939342 ended20:09:22.
Actual repaired pilot44872GPU seconds=12.464444GPUh including10 infrastructure;
first failed871 plus repaired44872 equals45743seconds=12.706389GPUh.
Exact ownership/source/nonce/accounting, own terminal/driver/scientific closure,
runtime/environment and full hash-matched transfers pass. The original W3/W4
managers remain PENDING at20:37:24 Berlin; monitoring stays active.
[Complete F5 results, mechanisms, comparisons and retained closure](docs/research/review-20261003/fifth-lane-results-20261004.md).
[Full F5 closure audit](run_data/fifth-20261004/final-audit-20261004T1845.json):2,149 tests pass,
three expected fixture warnings; sources, hashes, curves, runtime and artifact checks pass.

All results and terminal retention finished before the frozen science cutoff
October5 02:15 and retention bound03:00. The repaired pilot reserved one extra
GPU with a53040-second ceiling=14h44;
including the first attempt, the pilot ceiling is53911seconds=14h58m31. The
original four-wave campaign keeps its4-GPU/1120560-second ceiling, combined peak5.
No automatic retry/replacement, released-job cancellation, upload, commit/push or
cleanup is authorized. The existing October7 heartbeat stays active for pending original W3/W4 managers.
[New authorization, frozen schedule and evidence](docs/research/review-20261003/fifth-lane-relaunch-20261004.md).

The first attempt remains preserved: manager2939003 and GPU2939005 FAILED1:0 at
October3 22:23:08 Berlin; infrastructure2939004 COMPLETED0:0. Total871GPU seconds,
zero full science arms,68 hash-retained files. The original validator failed on
an empty archive's JSON-encoded infinity. FIFTH2 corrected-v3 source804176af...
remains unlaunched, authorization FALSE and its old00:35 window expired. This
new human request authorizes a separately frozen revised plan, with fresh nonces.
[Original failure and repaired replay](docs/research/review-20261003/fifth-lane.md).

## October 3 local landscape teaching preview: completed

A standalone viewer compares the three submitted policies on a real
two-reflectivity restriction of public donor `a4486bd98582c3fb58f2b94b`.
The CPU measured 169 grid points, 42 feasible, with 504.85 scored seconds.
Recorded main-loop batches: round 1 130, round 2 2, round 3 2; candidate replacements
retain evaluated parent identities. The 180-second teaching targets, fixed 192
coordinates and omitted expanded screening in rounds 2/3 prevent official
performance conclusions. Failed screening raw is retained. No cloud action or
submission change occurred. The full audit passed 2,123 tests; browser controls
and stopped playback were checked.
[Scope, receipts and reproduction](docs/research/2026-10-03-rounds-visualization-preview.md).
Viewer: `run_data/rounds-visualization-preview-20261003/index.html`.
The corrected viewer separates each round's map and curve and explains the
initial unrecorded interval. An additional bounded phase slice measured 324
points, 197 feasible, in 313.70 scored CPU seconds; `phase.html` shows its narrower
interference structure without borrowing the unrelated mirror-slice paths.
Periodic low regions do not establish independent full-space basins. Invalid
probe and interrupted source-drift attempt are retained separately.

## October 3 corrected four-wave schedule: W1 and W2 complete

W2 manager2937159, infrastructure2939071 and all four lanes2939072/73/74/75
completed0:0; manager ended October4 16:54:51 Berlin. All16 full science arms
and five qualifications reproduce locally; original campaign32of64.
Complete initial equal-topology means:N0.3014246976529906,
SGR0.27204130440865276,NP0.18609998357809618. SGR wins L1/L4, N L2, NP L3.
Omitting L3 changes the mean winner from NP to SGR; keep influential-case sensitivity.
Separate repeats favor N on both L1/L2. Repeat-only means:N0.26321552137203635,
SGR0.3421270695085869. Average seeds within each topology then weight L1/L2
equally: N0.2619362290350998, SGR0.302611612282923. NP has no repeat.
Four fresh cases and two pairs do not establish stable population ranking or
component causality. Both W1 repeats favored SGR; keep the approved schedule.
All12 SGR full science arms across W1/W2 accepted zero proposals.
N/SGR's L4 best arrived3.706/3.941seconds before horizon; preserve full horizons.

Final47 science files and184 allocation files hash-match. Across six W2 science
snapshots254 result/driver files cover16 full arms;16 complete curves reconstruct
exact endpoints without new Objective calls. Actual W2 aggregate238887GPU seconds
includes qualification, preparation and validation. W1+W2 total477955GPU seconds
is within the independent1120560-second ceiling. Exact identity/nonce/source,
terminal/runtime/result/driver and own frozen W2 predecessor checks pass locally.
W2 passes W3's predecessor gate; admission still requires W3's own checks.
W3/W4 managers remain PENDING at22:03 Berlin; no future GPU IDs are inferred.
[Complete W2 results, sensitivity, evidence and accounting](docs/research/review-20261003/wave2-results.md).

**W1 is complete and retained.** At October3 20:17:18 Berlin, infrastructure
2937162, N2937163, SGR2937164, NP2937165, paired-repeat2937166 and CPU manager
2937158 are all COMPLETED exit0:0. The manager ended at20:16:34. All16 full
science arms and five qualifications reproduce locally under their own frozen
validator. The413 unique result/allocation evidence files hash-match, alongside
158 frozen execution-source files. Exact terminal accounting and own frozen
succession/runtime checks pass, with no new Objective evaluations.
[Complete W1 results, curves, accounting and timetable](docs/research/review-20261003/wave1-results.md).
[October7 planning review: replication, mechanism gaps and addition costs](docs/research/review-20261003/october7-planning-review.md).

Four-topology initial mean losses: N0.2627111392, SGR0.3159825185,
NP0.2282958172. N wins L1/L4, NP wins L2, SGR wins L3. Removing L2 changes
mean winner from NP to N. SGR wins both separate paired repeats, but averaging
seeds within L1/L2 then equally weighting topologies still favors N0.1860492276
against SGR0.1956598499. NP has no second-seed result. All six SGR science arms
have zero insertions. **Keep broader coverage and the approved paired repeats.**
Four topologies do not establish a stable population ranking or justify an upload.

Actual W1 aggregate allocation:239068 GPU seconds=66.407778 GPU hours, including
infrastructure/qualification/validation; peak four GPUs. W2 manager2937159 began
October4 00:00:02 Berlin. W3/W4 managers2937160/2937161 remain
PENDING, eligible October5/6 midnight. These are submitted CPU managers, with
conditional future GPU admission. W1 and W2 pass their own successor predecessor closure gates.
The frozen science finish bounds are October5 10:00, October6 14:00 and October7
23:14:59 Berlin. W2 GPU IDs are registered above; no W3/W4 GPU IDs exist yet.
Eligibility is not a guaranteed start.
[Exact deployment](docs/research/review-20261003/relaunch.md).

Corrected authorized source:
2c174791328f1f9dbf1a73d4b55821d6576754f3b46197d8547727e117b6efbc.
The launch occurred October3 03:23 Berlin. Original CPU manager2937147 failed
before GPU work; specifically approved pending jobs2937148/2937149/2937150 were
individually verified and cancelled. All four old jobs are terminal with zero GPU
seconds; original frozen source, logs and exact accounting remain retained.
[Initial failure and correction](docs/research/review-20261003/launch.md).

The approved four-wave schedule contains64 full science arms and16 outcome-blind
fresh topologies, with method-slot rotation and separate paired N/SGR seed repeats.
W1/W2 completed32 arms/eight topologies; remaining32 arms/eight topologies stay planned.
Maximum reservation311.266667 GPUh; each wave reserves up to19h45 after allocation.
Authority ends October7 23:59:59 Berlin, with45min final retention allowance.
[Schedule and succession gates](docs/research/review-20261003/schedule.md).
Healthy released siblings survive failures; incomplete waves prevent later GPU
admission. Late starts never truncate full horizons. Allocated managers own
succession and retain validation/accounting independently of desktop SSH.

Forty-three focused correction regressions pass. Source/control/runtime checks
pass; refreshed repository audit passes2123 tests with three expected fixture
warnings. The30min heartbeat remains active through October7; prior October2
heartbeat stays paused. Submission366 and all retained raw/source remain unchanged.
Gdistinct is unqualified and excluded. No upload, commit/push or cleanup occurred.

## October 2 three-method campaign: complete and retained

**SGR wins both fresh cases.** Equal-topology K2/K3 mean feasible endpoint loss:
SGR **0.0372242839**, N **0.0565244128**, NP **0.1179309155**.
SGR minus N/NP is **−0.0193001289 / −0.0807066316**. Lower is better.
All nine full science arms and three separate qualifications are hash-retained
and reconstructed with each own frozen validator, without new Objective calls.
[Final report, comparisons, curves and accounting](docs/research/review-20261002/final-results.md).

| Case | N — current submission | SGR — repaired physics-guided candidate | NP — no-probe control |
|---|---:|---:|---:|
| Selected J2, optimizer seed 301003 | 0.3466378844 | **0.3262221518** | 0.4102116863 |
| Fresh K2, optimizer seed 302002 | 0.1875068478 | **0.1605645516** | 0.3180064028 |
| Fresh K3, optimizer seed 302003 | −0.0744580222 | **−0.0861159839** | −0.0821445719 |

J2 remains a selected-topology seed replication, excluded from the fresh mean.
K2/K3 are two consecutive unfiltered draws, with one optimizer seed per topology.
This supports SGR's complete policy on this small A100 panel. It does not establish
hidden-case generalization, H100 transfer, insertion benefit or isolated probe causality.
SGR has zero insertions across all three science cases. K2's four physical trials
were feasible but worsening; K3's four model proposals were rejected before trial.
K2/K3 probe events changed none of the captured optimizer-state arrays. All method
pairs diverged before probes after 130 matching value/feasibility batches.
[Full fresh-case evidence and updated curves](docs/research/review-20261002/fresh-progress.md).
[Separate J2 seed comparison](docs/research/review-20261002/j2-progress.md).

**All 15 registered jobs are terminal; exact campaign queues are empty.** N2934118
completed October 2 **22:59:33 Berlin**; SGR2934203 completed October 3 **00:01:45**;
NP2934254 completed **00:10:50**. Their CPU managers completed at22:59:39,
00:01:55 and00:10:55 respectively. No further run is scheduled under this campaign.
Actual aggregate use: **134,952 GPU seconds =37.486667 GPU hours**, including
54 seconds of historical failures/infrastructure. This is below the conservative
43.328889-hour ceiling and approved60-hour budget. Peak science GPUs: three.
[Actual timing and original bounds](docs/research/review-20261002/schedule.md).

Original source `4ce73d8b8c8161b27876ecdf373e8fa6e1100a3a3bc391ffc3be7bd725694561`;
SGR source `b8756027857a5627f6cd64251c7d2ef67f9c0e9c86be97e1ef82aa1545f59bcb`;
NP source `b67e00376d1571a612a3966502937d80197d443b31c2cb8a350f71a106330340`.
All source files, exact method ZIPs, seeds and full14,400-second horizons remain
preserved. Original SG2934119/NP2934120/R22934121 and binding gate2934135 failed
CUDA before Objective; no scores exist for those failures. Device NP2934204
expired DEADLINE without allocation/evaluations. Original/device/later NP
infrastructure passed. Node exclusion restored visibility without proving CUDA's
exact cause. No cancellation occurred; the separate late two-lane proposal was
never authorized or launched. Submitted366 and prior closed campaigns remain unchanged.
[Source-bound relaunch and terminal receipts](docs/research/review-20261002/relaunch.md).
[Historical failures](docs/research/review-20261002/runtime-failure.md).
[Updated supported research lessons](docs/agents/research-approach.md).

Repository audit: **2075 passed**, with three expected fixture warnings; artifact,
doctor, current campaign graph, compilation and diff checks passed. The
[retained closure checks](run_data/october2-20261002/final-retention/checks.json)
bind source, raw, figures, reports and terminal accounting. The heartbeat pauses
after this all-terminal retained closure. No resource extension is authorized.

## Final four lanes and repaired SGR: both campaigns closed

**All seven exact jobs are terminal and retained.** SGR **2932864** completed
`0:0` at **October 2 04:05:30 Berlin**, the final job. All **12 complete science
arms** and **six separate qualifications** reproduce under their own frozen
validators, with zero new Objective evaluations. Both original SG failures and
five unstarted assignments remain preserved. Exact campaign queues are empty;
no subsequent compute is scheduled under those closed campaigns. Submitted N366 stays unchanged.
[Complete final report, curves, sensitivity and exact accounting](docs/research/final-round-20261001/final-results.md).

**N beats B on the complete four-base initial-seed panel:** means
**0.2608297555 / 0.3402858353**, B minus N **+0.0794560798**. N wins three
of four cases; every leave-one-base-out mean still favors N. B exercised all
32 saved chains through eight epochs on every full case, with no recorded
mechanism failures. This breadth/depth bundle did not improve the measured mean;
component causality remains unresolved.
[Complete original four-base panel](docs/research/final-round-20261001/four-base-results.md).

**Repaired SGR is an exploratory challenger on its three common complete bases.**

| Common base | N | B | SGR |
|---|---:|---:|---:|
| J2 | 0.3945462163 | 0.4008468009 | **0.3432410081** |
| J3 | 0.1589104554 | **0.1324681250** | 0.1604290193 |
| J4 | 0.1747569658 | 0.4140422373 | **0.1706303570** |
| Three-base mean | 0.2427378792 | 0.3157857211 | **0.2247667948** |

SGR wins two cases against each comparator. Mean SGR minus N/B is
**−0.0179710844 / −0.0910189263**; omitting any one common base preserves
both mean orderings. Without J2 the lead over N shrinks to **0.0013040225**.
Compare these matched three-base means; SGR has no J1 result.
This is a failure-informed exploratory amendment, not untouched SG confirmation.
SGR uses EPYC7742 versus N/B EPYC7302; CPU throughput, shared-node load,
unmeasured SGR seed sensitivity and H100 transfer uncertainty remain distinct.

**No geometry proposal entered the optimizer.** SGR recorded five models per
case, with 5/1/4 physical trials on J2/J3/J4 and zero accepted proposals. J2
trials were physically infeasible; J3/J4 trials were feasible but worsening.
Four J4 trials represent two distinct physical points. J3's repair rejected
four records of one unsafe chart candidate before physical trial and completed
the horizon. This verifies that branch, not the exact original J1 failure whose
candidate/Jacobian were unretained. Insertion and child-update paths remain
unexercised. Favorable full-policy endpoints do not establish insertion benefit.
SGR was already ahead of N on J2/J4 before its first sparse event. On J3,
its lead at three hours reversed by four; retain the complete horizon.

The separate J1 N repeat **0.1701212265**, versus initial **0.3151053846**,
differs by **−0.1449841581**. This shows seed sensitivity on one base without
estimating a distribution; it remains outside initial-seed means. Original SG
and repeated SG J1 both failed during the third LP guard before 14,400 seconds.
Original SG J2–J4 and both J2 repeats never started; no prefix substitutes for
an accepted endpoint, and original SG/SGR sources are not pooled.
[SG failure](docs/research/final-round-20261001/sg-failure.md),
[R2 failure and lost repeat coverage](docs/research/final-round-20261001/r2-failure.md).

| Exact job | Terminal state | End, Berlin | Allocated GPU seconds |
|---|---|---|---:|
| Infrastructure 2932093 | COMPLETED 0:0 | October 1 10:03:33 | 11 |
| Original SG 2932138 | FAILED 1:0 | October 1 14:05:15 | 14,091 |
| Original R2 2932140 | FAILED 1:0 | October 1 18:28:45 | 28,966 |
| N 2932137 | COMPLETED 0:0 | October 2 02:40:37 | 59,503 |
| B 2932139 | COMPLETED 0:0 | October 2 02:54:50 | 59,633 |
| CPU manager 2932092 | COMPLETED 0:0 | October 2 02:54:53 | 0 |
| Repaired SGR 2932864 | COMPLETED 0:0 | October 2 04:05:30 | 44,884 |

**Combined closure verifies 551 retained files**, including accepted raw,
qualification, failures, runtime, validators, control/driver/dispatch and logs.
Accepted science comprises **169 files / 12 arms**. Total settled allocation is
**207,088 GPU seconds / 57.524444 hours**, including both failures, below the
80-hour approval and frozen 76.4-hour maximum. Source, physical bounds, seeds
and full 14,400-second science horizons stayed immutable. Peak was at most four
GPUs. No retry, further replacement, cancellation, remote cleanup, upload, commit
or push. Saved headroom grants no additional launch authority.
[Combined retained closure](run_data/final-four-sgr-20261001/retention-closed-20261002T021319.832130Z.json),
[paired calculations and mechanism receipts](run_data/final-four-sgr-20261001/analysis/J2-J4-complete-20261002T021319.832130Z.json),
[complete curves and source-bound figure hashes](run_data/final-four-sgr-20261001/analysis/complete-curves-20261002-v3.json).

[Final repository audit: 2,058 tests passed, three warnings](run_data/final-four-sgr-20261001/verification/20261002T022418.008453Z/audit.json).

Original source: `83d4bfdcf25162d4de1dc16e8b18b8b6fca4ca6c24e3bc29a7e66cbdc6d5395e`.
Replacement source: `ce2b229ecad53b071562812b9da36f92b2251263ed915c86446b8f9af01787b7`.
[Original launch](docs/research/final-round-20261001/launch.md),
[authorized replacement](docs/research/final-round-20261001/replacement.md).
The 00:08–00:59 Berlin SSH gap remains retained; Slurm advanced without SSH,
and observation resumed without resubmission. The campaign heartbeat is paused after final
report delivery; this chat stays open. No further compute or submission action.

## Current overnight N/NR campaign

**All three lanes are complete and retained.** N **2930587** ended October 1
**07:37:22 Berlin**, NR **2930588** at **07:37:09**, and zero-GPU CPU analysis
**2930575** at **07:37:35**. All five corrected jobs are COMPLETED `0:0`.
The independent cluster workers and validators completed through the SSH
observation gap. No workstation connection or sibling progress was required.

The final stable snapshot retains **241 files / 44,015,480 bytes**, with remote
and local hashes agreeing. All six complete four-hour feasible endpoints
reproduce under the retained frozen validator and match their own driver receipts.

| Case | N | NR | NR minus N |
|---|---:|---:|---:|
| O1 | 0.1708508010 | **0.1645577563** | -0.0062930447 |
| O2 | **0.1838760292** | 0.2162723717 | +0.0323963425 |
| O3 | **0.1696224484** | 0.1722757850 | +0.0026533365 |
| Equal-base mean | **0.1747830929** | 0.1843686377 | **+0.0095855448** |

N wins two cases and the mean; keep N as the reference. Removing O2 reverses
the mean to NR−N **-0.0018198541**. Removing O1/O3 favors N by **+0.0175248395**
and **+0.0130516489**, respectively. Three single-seed bases do not establish a
stable population effect or support promoting this NR policy. All NR arms
activated 64×24 refinement with its cost inside the native scientific clock.
N led O1 early but lost at four hours; NR led O2 at three but lost at four.

CPU analysis preserves 33 existing labels with cohorts separate and evaluates
**9/9 prospective N forecasts, zero gaps**, using three rules frozen before
endpoints. Local prefix/timestamp/hash reconstruction passes. At three hours,
recent-rate MAE is **0.0059256292** on these three cases. At O2's two-hour cutoff
its preceding 15-minute gain was zero, yet later gain was **0.1706577155**.
Continuation forecasts do not establish restart or branch-allocation value.

[Final results, complete plots, sensitivity and forecast evidence](docs/research/overnight-20260930/final-results.md).
[Closed final retention and terminal accounting](run_data/overnight-20260930/campaign-galvani-corrected/retained/20261001T053955.470099Z/retention-receipt.json).
[Earlier two-pair snapshot](docs/research/overnight-20260930/O2-interim-results.md).
[Verified launch receipt](run_data/overnight-20260930/launch-verified.json).
Final repository audit: **1,959 passed**; artifact, doctor, current graph, compile
and diff checks pass. [Audit receipt](run_data/overnight-20260930/paired-report/repository-audit.json).

Lifetime allocation usage is **90,613 GPU seconds / 25.170278 GPU hours**,
including all original failed GPU jobs and both corrected qualification jobs,
below the approved **104,400 / 29h** cap; peak two GPUs. Six full scored science
arms account for 86,400 seconds. Corrected infrastructure **2930576** used 2s
and NR qualification **2930577** used 890s; settled qualification total is 2,526s.

Initial mechanics **2930466** and **2930467** failed on GPU allocation before
scoring; no scientific outcome follows from those failures. Their 54 terminal
GPU evidence files are hash-verified locally. Initial GPU usage was **1,634s**;
new infrastructure plus qualification adds **892s** (settled total **2,526s**). Exact old CPU **2930464** was cancelled with
explicit approval and verified zeroelapsed accounting.

[Failure evidence and approved corrected-source amendment](docs/research/overnight-20260930/qualification-failure.md).
The new source is
`4c1afdd7c78a102dbfbdc45a0eae61bf03a54c9f021a94f9a6cccbe4c249e7ef`.
It restores the successful earlier runtime configuration and gates its identity
before evaluation, referring to retained historical exact-N qualification.
Both packages and six full science assignments stayed unchanged. No relaunch,
retry, replacement, further cancellation, remote cleanup, cluster switch or
upload occurred. Submitted N (366) remains unchanged; hidden-case ranking and
H100 transfer remain unverified. The overnight report is complete before 10:00;
the heartbeat stops after final delivery. No further compute is authorized.

## Completed second-seed repeats (September 30)

**All four authorized N/R repeats completed 0:0, are retained and validate
against frozen source. Keep N, already submitted as 366.** The last science
allocation ended at **13:53:33 Berlin**, before the 13:59 deadline. Final
campaign closure and analysis finished after the deadline; no replacement upload.

| Repeat | Exact job | Seed | Complete feasible endpoint | Completion, Berlin |
|---|---|---:|---:|---|
| F1 N | 2928374 | 930101 | **-0.0630782866** | 13:21:58 |
| F1 R | 2928373 | 930101 | -0.0436343483 | 13:15:21 |
| F3 N | 2928375 | 930103 | **0.0926970210** | 13:45:08 |
| F3 R | 2928376 | 930103 | 0.1751702685 | 13:53:33 |

N wins both repeated pairs. Repeat-only F1/F3 means: N **0.0148093672**,
R **0.0657679601**, difference **-0.0509585929**. Average repeats within each
topology, then weight F1/F2/F3 equally: N **0.0396932200**, R **0.1557772220**,
difference **-0.1160840020**. Leaving any topology out still favors N.
Keep initial-seed and repeat-only analyses separate; these repeats are not
new topologies, and no F3-S or S repeat is imputed. R is the refinement
challenger; S is the previous-submission comparator (213).

[Final repeat comparison, complete curves, raw traces and lessons](docs/research/2026-09-30-round3-repeat-final-results.md).
[Retention closure](run_data/round3-repeat-20260930/retention-closed.json)
binds all four arm closures, 29 retained files per arm, exact accounting and
support/dispatch/runtime-reuse receipts. Remote/local hashes match; the retained
frozen validator reconstructs every endpoint and matches on-node validation.
Driver completion and controller outcome/terminal hashes agree. Frozen source:
`4f9cb34cdaa036a717e2e96bf37accbe3f8acdac8e3a702348138d21b9a5dd38`.

All starts were admitted, with zero entry evaluations and complete 14,400-second
scored horizons. Science allocations used 14,687 / 14,681 / 14,670 / 14,664
seconds (F1 R/N, F3 N/R), each below 16,800. Infrastructure 2928369 completed
0:0 and used 70 seconds; exact unchanged runtime boundaries were qualified.
Total **58,772 allocated GPU-seconds** is below **67,440 authorized**;
scored science usage is **57,600 seconds**. No retry, replacement, cancellation,
shortening, remote cleanup or automatic upload. The four-repeat heartbeat was
deleted after final retention and validation; the old campaign monitor remains closed.
Final repository audit: **1,821 passed**; artifact, doctor, campaign graph and
compile checks all pass. The complete curves and values render in the review page.

F1's N-minus-R gap shrank from -0.401475 initially to -0.019444 in the repeat;
R's final best discovery arrived nine seconds before its budget ended. Repeated
ordering does not establish a stable margin. Preserve the dated
[13:05 incomplete snapshot](docs/research/figures/round3-repeat-20260930/loss-so-far.png)
separately from [complete curves](docs/research/figures/round3-repeat-20260930/loss-final.png).
H100 transfer and hidden-case ranking remain unverified.
[Exact prepared submission options](docs/research/2026-09-30-submission-options-and-repeat-reading.md)
remain available; current upstream static validation passes N/R/adapted-S,
while historical exact 213 is preserved and fails its direct-subclass check.

## Submission and next decision

**Submission 366 (N) was received for Public Round 3 at 02:51 Berlin:** portal
status **Submitting**, no score yet; an organizer will run it soon. The user
explicitly authorized this early submission of the strongest current candidate.
[Exact artifact and policy](submissions/current/manifest.json),
[upload and validation receipt](run_data/round3-submission-N-20260930/portal-submission-366.json),
[decision and deployment limits](docs/research/2026-09-30-round3-N-submission.md).
The unchanged tested N ZIP is `3a12230a9f149048fdf963b98a527f5e7787a808b8da8e7cba6f6b6b075c2e96`.
Submission 213 remains preserved: Round 2 score **0.178576, rank 10/60**;
[previous exact manifest](submissions/history/submission-213.json).
The earlier deadline panel nominated R. The completed independent fresh panel
now favors N on both cases and their mean. The completed F3 supplement also favors
N; final scientific review supports keeping the exact N already submitted as 366.
[Final comparison, sensitivity and retention](docs/research/2026-09-30-round3-final-results.md).
H100 transfer remains unverified.
The user's September 29 direction is to use Round 3 as a development checkpoint:
target a different, credible method with plausible performance upside and useful
hidden-evaluation information, then continue improving it before the final deadline.
S (submission 213) remains the original-panel comparator; retaining it is not
the default Round 3 recommendation merely because local superiority is uncertain.
Novelty alone does not establish expected improvement. The approved panel is
closed; distinguish candidate evidence, information value and deployment readiness.

Round 3 closes September 29 AoE (September 30, **13:59 Europe/Berlin**);
the final deadline is October 15 AoE. See the
[official timeline](https://github.com/artificial-scientist-lab/Learn2Design-2026#timeline).
H100 transfer remains unverified. N passed current upstream static validation and
three complete local cases; these do not establish official-container success or
hidden leaderboard rank. Only the last entry before the monthly deadline is
evaluated. This authorization covered one N upload; further uploads require approval.

## Approved Round 3 Galvani campaign

**Three independent one-GPU lanes have completed on Galvani.** The user requested
independent scheduling if the old bundle had not started. Exact bundle **2925981**
was still pending with zero elapsed and no workers; it was cancelled at **16:25:13
Berlin**. [All 25 mutable files and accounting are retained](run_data/round3-preparation-20260929/campaign-galvani-driver-fix/retention-cancelled-bundle.json),
with zero additional GPU usage. Its source and raw remain immutable.

The [current plan](docs/research/evidence/2026-09-29-round3-independent-plan.json)
keeps the same S/N/R ZIPs, seeds, nine assignments and **six complete four-hour
science arms**. Each lane independently runs mechanics, F1, validation, F2 and
final validation on the compute node. It needs no SSH connection or cross-lane
start barrier. Each allocation is **1 GPU / 4 CPUs / 32GiB / 09h45**. Latest
admission is before **21:00 September 29 Berlin**, final validation **06:45
September 30**, candidate freeze **08:00**. The prior 10:00 upload target was superseded by the user-authorized
N upload at 02:51; no further upload is authorized. Scheduler admission is not guaranteed; full horizons are
preserved for admitted lanes. No scientific retry or replacement is authorized.

| Lane | Exact job | Terminal state, September 30 Berlin |
|---|---|---|
| S | 2926282 | COMPLETED 0:0 at 01:01:54 on galvani-cn221 |
| N | 2926283 | COMPLETED 0:0 at 01:04:45 on galvani-cn226 |
| R | 2926284 | COMPLETED 0:0 at 01:13:20 on galvani-cn213 |

**All six full science arms are complete and validated.** Complete raw,
controller outcomes, driver receipts and exact terminal accounting are locally
retained; all 147 files passed remote/local hash checks. The
[original retention closure](run_data/round3-preparation-20260929/campaign-galvani-independent/retention-original-closed.json)
closes this original panel. Supplemental retention is also closed separately.

| Feasible endpoint loss, lower is better | S | N | R |
|---|---:|---:|---:|
| F1 | −0.1642674522 | **−0.3980800109** | 0.0033944974 |
| F2 | 0.3494340149 | **0.3210297116** | 0.3235969838 |
| Two-case mean | 0.0925832814 | **−0.0385251497** | 0.1634957406 |

N wins both cases, improving the mean over S by **0.1311084310** and over R by
**0.2020208903**. Leaving either case out preserves N's lead. R gains **0.0258370311**
over S on F2, but its larger F1 loss leaves its mean **0.0709124592 worse than S**.
This fresh panel does not confirm the earlier R nomination. The separately
reported F3 supplement also favors N. Two topologies and one
optimizer seed each do not establish hidden-score performance or repeatability.
[Results, sensitivity and exact evidence](docs/research/2026-09-30-round3-original-results.md).

F2 scored starts were September 29 **21:01:47 / 21:04:36 / 21:13:12 Berlin**.
All nine runtime compatibility fingerprints match, with constant GPU identity
within each lane. Cross-lane node/CPU/time differences remain possible confounders.
Original allocated usage is **90,711 GPU-seconds**, including all 58 pre-science
seconds, below the original **105,600** authorization. Hard allocation ends
**02:23:21 / 02:25:52 / 02:34:53** were unused limits, not completion times.

The user also approved a **fourth independent lane**, exact job **2927241**.
It **COMPLETED 0:0 at 06:05:19 September 30 Berlin on galvani-cn226**,
allocation start **21:56:17 September 29 Berlin**.
F3-N scored from **22:00:31** for its full four hours and completed successfully:
feasible loss **−0.0354388265**. Its complete raw and driver validation receipt are
retained, hash-verified and pass the frozen-source local validator.
[Immutable F3-N validation](run_data/round3-preparation-20260929/campaign-galvani-fourth-device-fix/retained/pair/F3-N-local-validation.json).

F3-R began scoring at **02:05:11.935766 September 30 Berlin**, with zero entry
evaluations, matched source/assignment/runtime hashes and a nonempty trace.
[Immutable R start validation](run_data/round3-preparation-20260929/campaign-galvani-fourth-device-fix/retained/pair/F3-R-start-validation.json)
confirms the same GPU as F3-N and the common runtime compatibility fingerprint.
R completed its full four-hour arm with feasible loss **0.1525389467**;
on-node and frozen-source local validation passed. Both arms used the same GPU
and CPU affinity. All **38 supplemental files** are retained and their hashes
reverified remotely and locally, including driver completion, controller outcome,
logs, raw and exact terminal accounting. The
[supplemental retention closure](run_data/round3-preparation-20260929/campaign-galvani-fourth-device-fix/retention-supplemental-closed.json)
is complete. Hard allocation end **07:11:17** was an unused limit.

| Supplemental common-case comparison, lower is better | N | R |
|---|---:|---:|
| F3 | **−0.0354388265** | 0.1525389467 |
| Three-case F1/F2/F3 mean | **−0.0374963753** | 0.1598434760 |

N wins all three common cases and their mean by **0.1973398513**; leaving any
one case out preserves N's lead. F3 was added after F1 and has no S arm; no S
value is imputed. Keep N (366). This is a small single-seed panel, with sequential
N-then-R timing and cross-lane node/CPU differences; hidden rank and H100 transfer
remain unverified. [Final evidence and candidate decision](docs/research/2026-09-30-round3-final-results.md).
The [supplement plan](docs/research/evidence/2026-09-29-round3-fourth-plan.json)
adds at most **36,000 allocated GPU-seconds** and peak **four GPUs**. Actual
qualification usage is **13 seconds** (one failed device-visibility probe plus
12 successful seconds), and its actual total is **29,355 GPU-seconds**;
combined actual campaign usage is **120,066**, below **141,600** authorized.
Its preregistered corrected ceiling is **33,541**, combined ceiling **139,129**
under the combined **141,600** authorization. The original three-lane caps remain
intact. No scientific retries or shortened arms occurred; no further upload is authorized.

The supplemental source is
`2bbf3652be4ac8cd037d5bbe55f790b660e164cd16f81a90044b08a854bd1270`,
prepared under `campaign-galvani-fourth-device-fix`; its [launch receipt](run_data/round3-preparation-20260929/campaign-galvani-fourth-device-fix/launch-receipt.json)
and retained pair identity bind job **2927241**. Qualification **2927239** passed,
13 retained files validated. Failed qualification **2927233** remains retained and
hash-verified in `campaign-galvani-fourth`, with zero Objective evaluations.
The new controls exclude its device-visibility failure node `galvani-cn213`;
existing R on that node remains intact. The frozen 52-input/53-member source,
eight focused pair tests and all **1,812 audit tests** passed. Report F3 N/R as
additional evidence, separately from the frozen two-case S/N/R panel.

The [launch receipt](run_data/round3-preparation-20260929/campaign-galvani-independent/launch-receipt.json)
binds these exact identities and source
`e99b44d6c8536e3e31c2fcbab31931a72eec484b20171774303ca233e3ab7024`
to private remote root `.../round3-a 100-20260929-1630`.
[Local and frozen-source checks](run_data/round3-preparation-20260929/campaign-galvani-independent/local-audit.json)
pass **1,804 tests**, nine focused lane tests, archive/import/control checks and
artifact/catalog audits. [Source comparison](run_data/round3-preparation-20260929/campaign-galvani-independent/source-review.json)
confirms unchanged workers, validators, runtime policy, scientific ZIPs and assignments.
[Fresh preflight](run_data/round3-preparation-20260929/galvani-preflight/independent-1630.json)
and [staging readback](run_data/round3-preparation-20260929/campaign-galvani-independent/uploaded.json)
passed. Infrastructure **2926281 COMPLETED 0:0**, ten GPU-seconds, and its
[source-bound qualification](run_data/round3-preparation-20260929/campaign-galvani-independent/infrastructure-validation.json)
validated all 13 retained files. Actual usage before the three lanes is **58
GPU-seconds**. The prelaunch maximum was **58 + 3 × 35,100 = 105,358**; the approved
ceiling **105,588** stays below the original **105,600** cap, peak three GPUs.

The [launch and retention record](docs/research/2026-09-29-round3-galvani-launch.md)
preserves failed probes 2925626/2925662, held rollback 2925654, qualified gate
2925680 and failed bundle 2925682. That bundle stopped before any worker or
Objective evaluation; [all 26 files are retained](run_data/round3-preparation-20260929/campaign-galvani-cgroup/retention-bundle.json).
Gate 2925966 used ten GPU-seconds and qualified the later cancelled 1510 source.
Never recover or resubmit these terminal jobs. The local schedule-only
`campaign-galvani-later-start` proposal is superseded and must not be dispatched.

The earlier [expert synthesis](docs/research/2026-09-29-round3-decision-and-schedule.md)
nominated R before this fresh confirmation panel. N now leads the completed
original panel and completed F3 supplement; final review supports keeping N (366).
All campaign retention is closed; the heartbeat stops after delivery of this
decision. Retained raw preserve node/runtime/time provenance. H100 transfer remains
unverified. No cluster switch, further upload or remote cleanup is authorized. Submission 213 remains
unchanged. Historical source bundles, including the unapproved H100 proposal,
remain preserved.

## Completed overnight campaign

**NIGHT-REFINE-001 is complete.** All 17 allocations finished COMPLETED 0:0 and
are retained with raw, logs, controller outcomes and exact resource accounting.
All twelve full 14,400-second endpoints validate against the frozen source.
No failed or missing arms, or incomplete panels. Last allocation ended September
28 at **09:22:47 Berlin**. The retention heartbeat was deleted after complete retention; no new compute
or submission action is authorized by completion.

| Case | S | P | Q |
|---|---:|---:|---:|
| C2 | .183628 | .186363 | .179338 |
| C3 | .177397 | .412897 | .413447 |
| N1 | .194079 | .183624 | .184480 |
| N2 | −.060111 | −.030061 | .207845 |
| Equal-case mean | .123748 | .188206 | .246278 |

P/Q mean deltas versus matched S are **+.064457 / +.122529**. Stress deltas are
+.119117 / +.115880; fresh deltas are +.009797 / +.129178. Both methods win N1
but lose N2. P wins one of four cases; Q wins two. Keep submission 213.
Two stress cases and two fresh contexts filtered to 1–8 source powers, each with
one optimizer seed, do not estimate the hidden score or establish repeatability.

- [Final results and interpretation](docs/research/2026-09-28-night-refine-final-results.md)
- [Final checkpoint with all raw receipt links](run_data/night-refine/monitoring/final-checkpoint-20260928.json)
  and [complete analysis](run_data/night-refine/derived/summary.json)
- [Launch and exact registrations](docs/research/2026-09-27-night-refine-launch.md)
- [Preparation](run_data/night-refine/preparation.json), [deployment](run_data/night-refine/deployment.json)
  and [frozen source manifest](run_data/night-refine/prepared-eeae3efecbc5/manifest.json)
- Source `eeae3efecbc5d9f9c83842a20868611f5c7bd542f8dacac8137f87801201c71e`;
  archive `79ec7f5f3a30ca2469cf8aafecab9b19d677147c676be050dc91150843965748`.

## Recent completed evidence

| Campaign | Outcome | Detailed evidence |
|---|---|---|
| SUNDAY-POWER-001 | All 15 allocations retained; eight full A runs, six locally validated. Two 1–2 ULP reconstruction discrepancies remain provisional. Provisional equal-case mean .208957 versus S .159086; both replicate panels lose. | [Final review](docs/research/2026-09-27-sunday-final-review.md) and [closure](run_data/sunday-power/monitoring/final-checkpoint-20260927.json) |
| FRESH-PANEL-FU-001 | Eight full arms validated. S/U/F means .159086/.239771/.237404. U and F are harmful on this panel. | [F/U results](docs/research/2026-09-27-fresh-panel-fu-results.md) |
| FRESH-PANEL-H-001 | Three full arms validated; H lane 1 failed final serialization. Four-case H mean .150196 is provisional and concentrated in one large gain. | [H results](docs/research/2026-09-27-fresh-panel-h-results.md) |
| FRESH-PANEL-001 | Four complete S curves survived a post-run validator failure; eight dependent H allocations were cancelled before scoring. | [Failure and retention](docs/research/2026-09-26-fresh-panel-validation-failure.md) |
| FRESH-PAIR-001 | Seed 427: U .305777 versus native N −.003734. Seed 428 remains unused in this record. | [First read](docs/research/2026-09-26-followup-first-read.md) |

Initial S/H arrays match; pre-intervention trajectories can diverge under wall-clock
schedules. Local power gains do not establish a causal four-hour gain. Current
interpretation and decision rules live in the [research guide](docs/agents/research-approach.md).
Old F/U monitoring is paused; the completed Sunday heartbeat is stopped.

## Future development

The [fresh September 28 review](docs/research/2026-09-28-fresh-review.md) adds
raw probe/cost/trajectory profiling, a measured
[interactive explanation](docs/concept-lab/review-20260928/index.html), and an
updated living paper. Q's initial radii fail 40/40 acceptance attempts; P's
best probe point comes from model samples in 13/18 episodes. Those findings
do not erase unfavorable full endpoints or identify a causal loss mechanism.

**DEADLINE-PANEL-20260928 is complete; W = R nominated.** All 18 allocations
(one infrastructure smoke, five mechanics and twelve four-hour science runs)
finished COMPLETED 0:0 and are retained/validated. Final wave ended September 29
at **12:06:21 Berlin**. No failed or missing approved arms remain.

| Case | S | N | C | R | U |
|---|---:|---:|---:|---:|---:|
| G1 | .163749 | .184018 | .205537 | .192693 | .180642 |
| G2 | .153853 | .278134 | .162795 | .081416 | .404785 |
| Common mean | .158801 | .231076 | .184166 | **.137055** | .292714 |

R's common-case mean delta versus S is **−.021746**: G1 loses by .028944,
G2 wins by .072437. The frozen all-six selector durably nominated R. U's G1
lead among challengers did not generalize to G2. This is one seed per case and
selection on the same two cases, not independent confirmation or a rank forecast.

The separate three-case S/N panel has G3 S .411347 versus N .005269; means
S .242983 versus N .155807, delta **−.087176**. N's G3 gain drives that result;
R has no G3 measurement. Do not compare R's two-case mean with N's three-case mean.
R is a changed-method nominee for the user's Round 3 checkpoint objective;
N remains relevant. H100 transfer and a submission change are separate work.

Exact accounting totals **180,543 GPU-seconds (50h 09m 03s)** versus the approved
203,700 cap; peak concurrency was three A100 GPUs. All science starts preceded
10:30 Berlin. The exact campaign queue is empty and its observer exited.
The continuation heartbeat was deleted after complete retention.
Wave 5 / arms 12–14 were omitted as approved; no repeat, replacement, H100 run,
Codabench upload or cleanup occurred. All original authorization, source,
transport failures and mechanics recovery provenance remain preserved.

- [Final results and interpretation](docs/research/2026-09-29-deadline-final-results.md)
- [Raw-linked summary and all accounting](run_data/deadline-panel/proposed-20260928-1000/derived/final-summary.json)
- [Final checkpoint and 18 validation receipts](run_data/deadline-panel/proposed-20260928-1000/monitoring/final-checkpoint-20260929.json)
- [Immutable R nomination](run_data/deadline-panel/proposed-20260928-1000/selection.json)
- [Launch and recovery record](docs/research/2026-09-28-deadline-launch.md)

Use the small [local experiment harness](lab/README.md) for new methods. Its
public context and endpoint scoring do not inherit old S architecture, source
count, corpus novelty, precision, hardware, telemetry or advancement gates.
Campaign-specific modules remain for their recorded protocols and reproduction;
active frozen bytes, original validator outcomes and raw evidence stay unchanged.
The [constraint audit](docs/research/2026-09-28-self-imposed-constraints-audit.md)
explains the old boundaries; the [cleanup record](docs/research/2026-09-28-harness-cleanup.md)
records implementation and verification. Cleanup alone establishes no performance gain.

## Evidence navigation and limitations

- [Catalog](research_artifact/catalog/README.md), [current campaigns](research_artifact/catalog/current_campaigns.json),
  [experiment graph](docs/research/current-experiment-evolution.md)
- [September 27 retrospective](docs/research/2026-09-27-astra-retrospective.md),
  [night comparison audit](docs/research/2026-09-28-night-comparison-audit.md),
  [Round 2 results](docs/research/2026-09-20-round2-results-review.md)
- The living paper is `technical_report/main.tex`. `research_artifact/PAPER.md`
  and source snapshots are historical; EXP056–062 executed-source coverage is partial.
- Older EXP118–123 have source-specific retention limits. U420 job 2904809 lacks a
  verified terminal result in this record. These gaps authorize no resource access.
- Bulk raw arrays are ignored local data; remote WORK is not a backup guarantee.
- Research remote is private `SebastianBoehler/Learn2Design-2026-research`, branch
  `main`. No commit/push is part of this cleanup. System git/make hit an Xcode
  license issue; GitHub Desktop's bundled git and `.venv/bin/python` work.
