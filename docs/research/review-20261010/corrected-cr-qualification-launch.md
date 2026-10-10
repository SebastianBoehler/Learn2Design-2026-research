# Corrected C/R/CR deployment, October10

**17:36:48 Berlin verified resumption:** SSH access is restored. All three fresh
qualifications completed0:0 and retained full histories/traces replay as
semantic-qualified. C2953849 ended15:29:59, CR2953850 at15:30:00 and R2953851
at15:30:51. All30 fresh science requests have matching source/package/nonce
release proofs and are eligible; none remain held. Six RUN,24 PENDING for
`QOSMaxJobsPerUserLimit`. The original30 healthy science still RUN, so36 GPUs
are occupied by this campaign. All60 active controllers validate ownership and
commands. No four-hour endpoint is available yet.

Three C and three CR replacements started15:30:23–15:32:53 and pass runtime.
The24 pending requests include all ten R, seven C and seven CR. Estimated
running-replacement endpoints are19:30–19:40 plus export overhead. Remaining
requests may start as the original wave completes around18:23–18:30, then finish
around22:30 or later; allocation timing remains conditional. Full14400-second
budgets and the approved absence of a science actual-start cutoff remain exact.
This observed completion/release while local SSH access was expired supports
SSH-logout durability. Login-host restart survival remains unqualified.

Evidence: [original live state](../../../.journal/day-review-20261010/individual-dispatch/observations/20261010T153625Z/validated-state.json),
[corrected live state](../../../.journal/day-review-20261010/individual-dispatch/observations/20261010T153642Z/validated-state.json),
[resumption summary](../../../.journal/day-review-20261010/qualification-repair/live-resumption-1736.json),
[30 exact release proofs](../../../.journal/day-review-20261010/qualification-repair/release-verification-1736.json).
The three immutable validated closures and hash-checked raw histories/traces are
under `.journal/day-review-20261010/individual-dispatch/terminal-cache/day-review-20261010-corrected-99c758f6/`.
Qualification losses0.361341(C),0.385142(CR),0.427240(R) describe the2100-second
engineering gate only; they do not establish comparative four-hour performance.

**14:56:31 Berlin follow-up:** all three qualifications RUN with passing runtime;
all30 science jobs remain held and all33 controllers validate. The
[latest exact state](../../../.journal/day-review-20261010/individual-dispatch/observations/20261010T125620Z/validated-state.json)
supersedes the earlier R-pending state below. No fresh qualifier is terminal yet.
C/CR actually started14:50:21; R actually started14:50:51. All three are
estimated to finish qualification around15:30–15:35 plus verification overhead.

At **14:50:54 Berlin**,all **33 fresh worker identities are registered**.
C and CR qualifications RUN with successful allocated runtime. R is eligible
PENDING for Priority. All30 science requests are PENDING `JobHeldUser`, awaiting
their exact matching successful qualification and semantic/source/package proof.
All33 controllers are alive under their expected owner and command.

The human requested correction and relaunch, then chose **“Allow later starts
to run all30.”** Fresh science has **no actual-start cutoff**. Each job retains
14400 Objective seconds and4h30 allocation time, exact optimizer packages,
topology/optimizer seeds and the eight-primary/two-repeat structure. Fresh
qualifications retain2100 scored seconds,45-minute allocations and the16:15
start window. Release proof must pass before16:15. The30 healthy original
experiments remain unchanged and running, reverified at14:52:36.

| Task | Actual job | State at14:50:54 Berlin | Timing |
|---|---|---|---|
| Fresh infrastructure |2953846|Validated COMPLETED0:0|14:47:51–14:48:02 actual|
| C qualification |2953849|RUNNING; runtime passes|14:50:21 actual start|
| CR qualification |2953850|RUNNING; runtime passes|14:50:21 actual start|
| R qualification |2953851|PENDING Priority|No actual start yet|
|30 C/R/CR experiments|2953852–2953881|Verified held numeric IDs|Matching qualifications required|

Exact immutable registrations authorize observation; never infer scope from a
numeric range. C/CR qualification completion is estimated around15:30–15:35,
including startup/export/verification. R depends on actual allocation, then
approximately40 minutes. No fresh qualification has passed terminal validation yet.

Normal Slurm permits36 concurrent jobs and300 submitted. With30 experiments
running, at most six additional one-GPU jobs can run simultaneously. Some
replacements may start after the healthy wave completes around18:30; full-budget
endpoints may arrive around22:30 or later. The21:00 review must label those arms
incomplete. Already authorized queued replacements may finish overnight; this
does not authorize another campaign.

The verifier now requires successive **exact** batch occurrences. Repeated
parameters no longer force matching to the earliest historical evaluation.
Loss, feasibility and scored-time checks remain exact. All three original raw
qualification histories replay under the corrected verifier with zero Objective
calls. Original FAILED qualifiers and30 zero-evaluation science closures remain.

Fresh source aggregate:
`e89fbe29cad1c0b2148f0daee93d0d1eb7470ad9b01aaa3616cdaf46f783b7d3`.
All57 executed source files freeze separately. Only matching and the explicitly
authorized start policy differ; all55 parent files remain byte exact. Numerical
package ZIPs/members are unchanged. A local90-second upload timeout preceded any
scheduler invocation. Copying existing exact package bytes on-cluster and uploading
the small harness resolved transfer; it was not a job retry. Gate2953846 validates
A10040GB/CUDA13/JAX GPU/x64 and sources. All2381 tests, artifact/doctor/28-campaign
audits and compilation pass.

Evidence:

- [Authority](../../../.journal/day-review-20261010/qualification-repair/AUTHORITY.md),
  [deployment](../../../run_data/day-review-20261010/deployments/day-review-20261010-corrected-99c758f6/deployment.json),
  [33 exact requests](../../../run_data/day-review-20261010/deployments/day-review-20261010-corrected-99c758f6/individual-worker-plan.json),
  [parent lineage](../../../run_data/day-review-20261010/deployments/day-review-20261010-corrected-99c758f6/successor-lineage.json).
- [Verified state](../../../.journal/day-review-20261010/individual-dispatch/observations/20261010T125050Z/validated-state.json)
  and [raw snapshot](../../../.journal/day-review-20261010/individual-dispatch/observations/20261010T125050Z/snapshot.json).
- [Infrastructure verdict](../../../.journal/day-review-20261010/individual-dispatch/observations/20261010T124839Z/tasks/infra-corrected-99c758f6/validated-infra.json),
  [retained replay](../../../.journal/day-review-20261010/qualification-repair/retained-replay-99c758f6.json),
  [audit](../../../.journal/day-review-20261010/qualification-repair/audit-99c758f6.json).

Detached clients retain accepted SSH-logout durability; host restart survival
remains unqualified. Monitor both deployments read-only. No automatic retry,
frozen-source edit, reprioritization, cancellation of released jobs, cleanup,
external message, upload, Gitpush or Codabench change is authorized.
