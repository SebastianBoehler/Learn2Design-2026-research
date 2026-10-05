# One repaired SG replacement, October 1

**Terminal closure, October 2:** both campaigns are complete and fully retained.
SGR 2932864 completed 0:0 at 04:05:30 Berlin; all seven exact jobs are terminal.
N beats B on the full four-base panel. Separately repaired SGR improves the
matched J2/J3/J4 mean over N/B, with zero accepted geometry proposals and a
CPU model difference. Total settled allocation, including failures, is 57.524444
GPU-hours; no further compute is scheduled. The dated records below preserve
launch history. [Final results, curves, sensitivity and retention](final-results.md).

The user explicitly requested a fourth replacement lane after original SG
2932138 failed. **SGR job 2932864 is RUNNING**, with actual allocation start
**October 1 15:37:26 Berlin** on `galvani-cn227`. Its latest allocation end is
**October 2 06:06:26**. The prior 16:09:10 queue forecast was superseded by the
actual start. Immutable ledgers and live Slurm ownership, nonce, resources and
paths match every frozen deployment field. Its own zero-evaluation infrastructure
and qualification gates passed on an A100. Qualification is complete and its
13 evidence files reproduce locally under the exact frozen validator. **J2-SGR
scoring began at 15:56:15 Berlin**, with four-hour scoring finish expected
**19:56:15**, followed by independent validation. Original N 2932137, B 2932139
and R2 2932140 remain RUNNING at the 16:07 observation.

## October 1 20:07 result

J2-SGR completed and validated at **0.3432410081**; its13-file raw inventory
is hash-retained and reproduces under its own frozen validator. SGR improved
over N/B on this common case, with no accepted geometry proposals. It ran on
a different EPYC CPU model; keep runtime throughput uncertainty explicit.
J3 scoring began **20:00:49 Berlin**, expected four-hour finish **00:00:49
tomorrow**, then independent validation. Exact N/B/SGR and CPU manager remain
RUNNING; original R2 is now a retained terminal failure. Earlier states above
retain their dates.
[First complete result, causal limits and source-bound evidence](sgr-first-result.md).

## October 2 00:59 restored observation

The user refreshed SSH; source-bound observations resumed. SGR J3 validated
at **0.1604290193** and its13-file raw inventory reproduces under the frozen
validator. It lost this case to N/B; J2 drives its favorable partial mean.
The safety branch rejected four records of one identical unsafe chart candidate,
with no physical trial. No proposals entered the optimizer. The original J1
failed candidate remains unavailable, so its exact cause is not reproduced.
SGR J4 began **00:05:23**, expected scoring finish **04:05:23**, then validation.
All three GPU jobs and CPU manager remain RUNNING; Slurm advanced during the
SSH gap. No job was resubmitted or changed.
[Two complete cases, guard evidence and final clocks](sgr-two-base-results.md).

## Scientific amendment and success check

SGR keeps SG's objective, every physical constraint, chart bounds, LP tolerances,
native optimizer and sparse schedule. When the solver reports success but its
candidate violates the existing chart/model guard, SGR explicitly rejects that
candidate and records its delta, normalized coordinates and individual guard
violations. It then follows SG's declared no-proposal radius transition. Unsafe
points never reach physical evaluation. Actual solver failures still stop the lane.

The failed original run did not preserve its exact third-event Jacobian or LP
candidate; the precise violated bound remains unknown. This repair is a declared
policy amendment informed by a failure, with regression checks for unsafe candidate
rejection and safe solver behavior. It is not an exact reproduction of that failure
or evidence of improved four-hour performance. GPU qualification remains required.

Success requires own infrastructure and qualification validation followed by three
complete14,400-second science horizons and independent validation. The common
J2/J3/J4 topology, base hashes and initial optimizer seeds come from the original
outcome-blind panel. Previously observed J1 is excluded. Compare SGR against the
original N/B only on common complete validated cases. Keep original SG, SGR,
qualification and repeat-seed evidence separate; do not fill missing endpoints
with prefixes or pool different source variants. H100 transfer is untested.

| Stage | Frozen scored horizon | Latest validated finish from actual 15:37:26 allocation start |
|---|---:|---|
| Own infrastructure then known-F2 qualification | Zero then600s | October1 16:06:26 |
| J2-SGR, optimizer seed101003 | 14,400s | October1 20:46:26 |
| J3-SGR, optimizer seed101004 | 14,400s | October2 01:26:26 |
| J4-SGR, optimizer seed101005 | 14,400s | October2 06:06:26 |

These finish times use full participant/validator caps and require passing own gates; scored endpoints can appear
earlier and are accepted only after validation. Admission must occur by
**October1 18:31 Berlin** to fit the full14h29 allocation before
**October2 09:00 Berlin**. Late admission records not-run; no truncated science.

## Exact resources and source

The single replacement allocation requests1GPU,4CPUs,32GiB,14h29 on Galvani,
user`gfh527`, account`gehler`, partition`a100-galvani`, QOS`normal`, SSH alias
`mlcloud-galvani`. The frozen deadline is09:00 Berlin tomorrow, with no requeue.
The allocated driver owns infrastructure, qualification, every case and each
validator. It advances without SSH, a workstation process or a sibling gate.
A failed stage stops its own sequence. No automatic retry or further replacement.

Joint conservative maximum:

- Three unchanged original lane ceilings:206,100 GPU seconds.
- Failed original SG settled allocation:14,091 seconds.
- Original infrastructure conservative ceiling:240 seconds.
- Entire new allocation, including its own infrastructure:52,140 seconds.

Total **272,571 GPU seconds /75.714167 GPU-hours**, below both the original
76.4h allocation ceiling and approved80h cap. Peak remains four GPUs. This counts
the failed allocation; it does not reset its usage or spend saved time twice.

Replacement campaign:`FINAL-FOUR-SGR-20261001`.
Remote root:`/mnt/lustre/work/gehler/gfh527/learn2design/final-four-sgr-20261001-1515`.
Task and nonce:`final-four-sgr-20261001-1515-sg`.
Source SHA256:`ce2b229ecad53b071562812b9da36f92b2251263ed915c86446b8f9af01787b7`.
SGR package SHA256:`dd17e7da9408be50b3ac140a7e6d0ee8253619e17ac0b06f337cdde3a8637e24`.
Batch SHA256:`14d6b316b2f4f2e8f6d36c59f265231db2db57a5b0a5b22b8fdce698482a93b9`.

Original source and all original jobs remain immutable. The new bundle copies
original frozen source bytes and adds only the separately identified repair,
packaging and allocation driver. Submitted N366 is unchanged; no upload authorized.

## Checks and monitoring

Focused repair/original SG checks:21 passed. Replacement/controller checks:113
passed. Full required audit equivalent:2,058 passed,3 warnings; artifact validator,
doctor, campaign audit, compile and diff checks passed. Live preflight verified
cluster/user/account/QOS/partition/runtime and found zero immediately available
GPU slots. Remote staging verified every source/control hash before submission.

The existing30-minute heartbeat monitors both exact campaign roots. Run read-only
`PYTHONPATH=. .venv/bin/python run_data/final-four-sgr-20261001/observe.py` for
source-bound, hash-checked replacement observations; original observer stays scoped
to original jobs. Preserve observation gaps if SSH auth expires; never resubmit.
Retain raw, source, identity, control logs, failures and accounting at closure.

[Frozen plan](../../../run_data/final-four-sgr-20261001/frozen/plan.json),
[audit receipt](../../../run_data/final-four-sgr-20261001/verification/audit.json),
[preflight](../../../run_data/final-four-sgr-20261001/preflight/receipt.json),
[remote staging](../../../run_data/final-four-sgr-20261001/staging/receipt.json),
[immutable launch request](../../../run_data/final-four-sgr-20261001/launch/request.json),
[launch acknowledgement](../../../run_data/final-four-sgr-20261001/launch/acknowledgement.json),
[verified exact scheduler/source observation](../../../run_data/final-four-sgr-20261001/observations/20261001T133116.048227Z.json).

[Actual start, runtime and source-bound snapshot](../../../run_data/final-four-sgr-20261001/observations/20261001T133852.026381Z.json),
[hash-retained activation evidence](../../../run_data/final-four-sgr-20261001/activation-retention/20261001T133852.026381Z/receipt.json).

At the 16:09 observation, SGR qualification passed its 600-second feasible
lifecycle and model/trial gate: **5 models, 5 actual trials, zero accepted proposals**,
with **152.058 seconds** charged probe work. Complete participant plus validation
stage elapsed 859.769 seconds. All 13 raw files, including event vectors, runtime,
trace and source-bound validation, are hash-retained and reproduce with no new
Objective evaluations. Its accelerated qualification events are separate from
full-science events. The unsafe-LP rejection branch did not occur in this
qualification; child insertion and subsequent updates remain unexercised. No
four-hour repaired-SG performance conclusion follows yet.

[Complete qualification retention and reproduction](../../../run_data/final-four-sgr-20261001/stage-retention/20261001T140914.181706Z/receipt.json),
[J2 clock, runtime and validated gate snapshot](../../../run_data/final-four-sgr-20261001/observations/20261001T140904.479587Z.json).
