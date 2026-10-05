# Deadline panel: complete four-wave results

September 29, 2026. All 18 approved allocations completed with exit 0:0:
one infrastructure smoke, five mechanics prefixes and twelve full science arms.
All raw, runtime/source identities, logs, controller outcomes and accounting are
retained locally. Every science endpoint passed the frozen policy, horizon and
raw-reconstruction checks. Final archive hashes were checked against all 18
validation receipts. No failed or missing approved arms remain.

## Result and nomination

Lower loss is better. These are full 14,400-second feasible endpoints on A100.
Each case has one optimizer seed, shared across its methods.

| Case | S submitted | N native | C ranked refinement | R uniform refinement | U random survivors |
|---|---:|---:|---:|---:|---:|
| G1 | .163749 | .184018 | .205537 | .192693 | .180642 |
| G2 | .153853 | .278134 | .162795 | .081416 | .404785 |
| Common two-case mean | .158801 | .231076 | .184166 | **.137055** | .292714 |
| Mean minus S | 0 | +.072275 | +.025365 | **−.021746** | +.133913 |

The frozen six-result selector nominated **W = R**, saved durably in
[selection.json](../../run_data/deadline-panel/proposed-20260928-1000/selection.json).
R refines all 64 screened candidates for 24 steps before the submitted mixed-clock
continuation. Its 1,536 refinement evaluations match C/U's evaluation count;
it does not eliminate half the candidates midway through this refinement.
Nomination is not independent confirmation or submission authorization.

R loses G1 to S by .028944 but wins G2 by .072437. Its two-case mean improvement
is therefore .021746. U's G1 lead among challengers reverses on G2; C loses to S
on both. This favors testing R further over extrapolating U's first-case lead.
It does not prove early selection is universally harmful or uniform depth is
the causal reason for R's gain. Both cases participated in choosing R, and there
is no repeat seed or independent confirmation in the reduced schedule.

Keep the broader S/N result separate: G3 is S .411347 versus N .005269, giving
three-case means S .242983 and N .155807 (N minus S −.087176). N loses G1/G2
and wins the three-case aggregate through G3. R has no G3 measurement; its
two-case mean cannot be compared with N's three-case mean to claim dominance.

For the user's Round 3 development-checkpoint objective, R is now a concrete
changed-method nominee with measured upside; N remains a relevant comparator.
Hidden-topology performance, repeatability, H100 transfer and competitor rank
remain unestablished. An exact package and any further qualification are separate
work; submission 213 was not changed by this campaign.

## Completion and resource accounting

| Final arm | Slurm job | Node | End, Europe/Berlin |
|---|---|---|---|
| R G2 | 2924464 | cn214 | September 29, 12:06:21 |
| U G2 | 2924463 | cn240 | September 29, 12:06:04 |
| C G2 | 2924462 | cn213 | September 29, 12:06:12 |

All science allocations started before the September 29 10:30 Berlin cutoff.
Exact terminal elapsed accounting totals **180,543 GPU-seconds = 50h 09m 03s**,
including qualification, against the reduced **203,700-second** cap. Reconstructed
peak concurrency is three GPUs. The final scoped queue is empty and the local
observer released its lock. The continuation heartbeat was deleted after complete
retention. No released job was cancelled, retried or replaced.
Arms 12–14 / wave 5 were omitted as approved. Unused allocation does not authorize
another run. Remote raw and local originals remain preserved; no cleanup occurred.

SSH expired at 11:25 Berlin and was restored at 11:26. The same observer continued
and retained the final results. Earlier mechanics recovery and the overnight
wave-3 retention interruption retain their original provenance in the launch record.
Future overnight schedules must advance through cluster-side validation without
depending on workstation SSH, as recorded in the ML Cloud runbook.

## Evidence

- [Complete summary, exact scores, raw paths and accounting](../../run_data/deadline-panel/proposed-20260928-1000/derived/final-summary.json)
- [Final checkpoint and all 18 validation receipts](../../run_data/deadline-panel/proposed-20260928-1000/monitoring/final-checkpoint-20260929.json)
- [Final exact-job scheduler snapshot](../../run_data/deadline-panel/proposed-20260928-1000/monitoring/20260929T101015.382351Z.json)
- [Launch, frozen identities and recovery](2026-09-28-deadline-launch.md)
- [Reduced schedule authorization](../../run_data/deadline-panel/proposed-20260928-1000/execution/reduced-schedule-authorization.json)

Scientific source: `ecf18801de6fdf56fea2e3689d7174c083f0851d97c0948b961ac81146b5688c`.
The source ZIP and all 48 archived members match their registered hashes; the
operational modules and selector remain frozen. Local plan JSON uses sorted keys;
it is semantically identical to the hash-verified archived plan used for selection.
