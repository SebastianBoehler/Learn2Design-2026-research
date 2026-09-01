# EXP-074R: detached topology-319 recovery and diagnostic population scaling

Status: preregistered; launch approved by the user on 2026-09-01.

## Zero-evaluation transport amendment

The first EXP-074 control-plane attempt completed only remote dependency setup.
Before the GPU probe or any Objective construction/evaluation, exact result
fetches deterministically failed because the SSH adapter passed `-n` to rsync,
closing rsync's protocol stdin. The failed attempt remains immutable in
`campaign.json` under source `a78f8fa4...` and git commit `2c2020c`.

EXP-074R removes `-n` only from rsync's transport while retaining it for normal
bounded SSH commands. It adopts the already-approved exact pod and original
provider deadline; it cannot provision, relaunch, or extend a resource. Remote
task IDs use an `exp074r` prefix so the changed setup specification cannot
collide with the failed attempt. Scientific algorithms, seeds, budgets, gates,
and the maximum provider exposure are unchanged.

## Bound evidence and question

EXP-072 selected `parallel8-archive20-archive60`, but its fresh-topology lane
ended after only the topology-319 control was durably synchronized. EXP-073
attempted the missing candidate and failed when its one foreground SSH session
reset. EXP-074 asks whether that one comparison is decisively positive and, only
then, whether 16 or 32 parallel chains improve the already-approved diagnostic
population screen. Frozen EXP-070--073 bytes remain unchanged.

Bound inputs:

- EXP-072 source SHA-256:
  `301ae7a9fd15f9b8fdd81655ec08a5467bce7a5794403120cc83b501b19eda70`.
- EXP-073 source SHA-256:
  `037d6481efd9368169157dea23aebd85bf54a369c6b218dad53880d2661b5e42`.
- Stage-A summary SHA-256:
  `82a0bd85f6f1793c0d8d36224f71dc4a9f033779ae128cef497b0b0eb5603000`.
- Inherited topology-319 control SHA-256:
  `a798c717109f2a6cc3e9ca450b56432acbaeb0af2353ad1c4d686d49080a06ef`.

## Recovery lane

Run topology 319, optimizer seed 72101, 1,200 scored seconds, and the exact
EXP-072 `parallel8-archive20-archive60` scientific implementation. Compare it
first with the hash-bound inherited control.

- Direct pass: candidate-minus-control loss at most -0.20 and evaluation ratio
  at least 1.8x.
- Direct stop: loss harm at least +0.75 while throughput is at least 1.8x.
- Otherwise run exactly one fresh matched control on the same pod, then require
  the direct-pass thresholds against that control; any other result stops.
- Base and initial-fork fingerprints must match in every comparison.

## Conditional diagnostic scaling lane

Only after recovery passes, run populations 8, 16, and 32 for 600 scored
seconds on reused diagnostic topology seeds 140 and 144 with optimizer seed
73101. Order is forward on 140 and reversed on 144. The scientific behavior and
gate are the frozen EXP-073 design: a larger population is eligible only with
more evaluations on both seeds, at least one loss win, negative mean loss delta,
and worst harm no greater than +0.75. Select the eligible arm with lowest mean
delta, or stop scaling. This is diagnostic reuse, not fresh-topology evidence.

## Executor, resource, and stop contract

Every setup, probe, and scientific command runs under the shared detached,
idempotent remote-task supervisor. SSH performs only bounded submit, inspect,
and exact-SHA-256 result fetches. Task IDs cannot be relaunched with changed
specifications. Resource loss, source mismatch, invalid rows, failed worker, or
deadline exhaustion fails closed while retaining valid durable rows.

One exact secure `NVIDIA A100-SXM4-80GB` at $1.59/hour is allowed, named
`learn2design-exp074-detached-recovery-a100sxm-20260901`, with a provider
termination deadline three hours after creation. Maximum exposure is below $5
and additionally bounded by the approved $12 cap; projected balance must retain
$4. There is no relaunch or deadline extension. Cleanup requires exact pod ID
and name. No fresh topology, four-hour run, Codabench, W&B, latenttrace, or
submission mutation is authorized.
