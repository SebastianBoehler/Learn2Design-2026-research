# Proposed reduced deadline schedule

Prepared September 28 at the original 16:00 Berlin schedule gate; **approved
at 18:32 Berlin** when the user requested resolving the blocks and starting the
next three lanes. Durable amendment:
`run_data/deadline-panel/proposed-20260928-1000/execution/reduced-schedule-authorization.json`.
Original frozen source, task identities and authorization receipts remain unchanged.

R/U jobs 2922542/2922541 completed 0:0 at 17:51 Berlin. The user authorized
resolving the stale local observer left after the login reboot. Recovery uses
the same exact jobs and frozen controller, with fresh observation task identities;
no replacement GPU job. Raw qualification must pass before science release.

## Approved reduction

Keep the original order and exact controls for waves 1–4 (arms 0–11). Omit the
entire unsubmitted final repeat wave (arms 12–14); do not render/upload arm 14.
This preserves S/N on all three contexts and C/R/U on both common contexts, at
the cost of the second optimizer-seed comparison. No method, seed, source,
four-hour scored horizon or allocation limit changes.

Select W durably only if all six complete C/R/U records pass the existing gate;
selection then supports nomination, not a repeat run or submission upload.

| Stage | Exact arms | Berlin timing/status |
|---|---|---|
| mechanics-b | R/U jobs 2922542/2922541 | Completed 17:51; recovered and validated |
| wave-1 | 0–2: S G1a, N G1a, S G2a | Completed Mon 22:41; retained and validated |
| wave-2 | 3–5: N G2a, S G3a, N G3a | Completed Tue 02:49; retained and validated |
| wave-3 | 6–8: C/R/U G1a | Completed Tue 07:00; retained and validated |
| wave-4 | 9–11: R/U/C G2a | Running since Tue 08:01:35–37; allocation limits 12:31:35–37 |
| wave-5 | 12–14: S/N/W G1b | Omitted; never submitted |

Wave 3 completed at 07:00. Expired workstation SSH blocked retention until
reauthentication at 07:58. The existing observer then retained/validated all three,
and wave 4 started at 08:01:35–37. Expected scored finish is around 12:06 if
warmup resembles earlier waves; allocation limits are 12:31:35–37. No further
wave is authorized. The first-dispatch gate was met Monday 18:36 and all twelve
science allocations started before Tuesday 10:30.
For this revision, do not dispatch wave 1 at or
after Monday 20:00 Berlin. If it cannot be dispatched by then, return for another
decision. Keep the existing Tuesday 10:30 actual science-start cutoff on every
arm and skip unstarted trailing stages if necessary; preserve already released
jobs and retain late-cutoff failures. Do not compress or reorder waves to catch up.

At most three simultaneous A100 GPUs. Twelve science arms allocate at most
194,400 GPU-seconds (54 hours), plus the existing infra/mechanics caps of 9,300:
**203,700 GPU-seconds = 56 hours 35 minutes total**, within the original 252,300.
Unused budget authorizes no substitutes. No retries, new arms, source changes,
H100 work, Codabench upload, cancellation of released jobs or cleanup.

## Resume conditions and evidence

Approval is recorded separately because the original proposal required revision
for a start later than Monday 16:00. Before any
release, restore transport, respect the launch lock, recover observation of the
same exact R/U jobs when permitted, and pass all five mechanics qualifications.
Use `lab.deadline_panel.launch` for each approved wave. Original immutable
proposal/plan files remain evidence; record approval as a separate amendment.

Evidence under `run_data/deadline-panel/proposed-20260928-1000/`:

- `monitoring/20260928T134912.492755Z.json`: last successful exact-job observation.
- `monitoring/20260928T140419.025601Z.json`: SSH timeout and held local lock.
- `execution/intents/`: only infra, mechanics-a and mechanics-b exist at the gate.

The heartbeat advances approved waves 1–4 after each validation barrier. Stop it
only when all approved work is terminal and retained.
