# R2 SG repeat interrupted; N J2 validated

At October 1 18:38 Berlin, original replication allocation **2932140** is
FAILED `1:0`. Exact accounting records **10:25:59–18:28:45**, **28,966 GPU
seconds / 8.046111 GPU-hours**. Its accepted J1-N repeat remains retained and
validated at 0.1701212265. J1-SG-r2 failed; **J2-SG-r2 and J2-N-r2 never started**.
The allocated lane stopped autonomously. No resubmission, cancellation or source
change occurred. N2932137, B2932139, repaired SGR2932864 and CPU manager2932092
remain RUNNING at the source-bound observation.

## Exact failure and evidence limits

J1-SG-r2, optimizer seed201002, stopped at **12,963.943 scored seconds**.
Its third sparse event, threshold12,960, raised
`SG LP solution violates its declared chart/model bounds`, the same compound
guard as initial-seed J1-SG. First two events consumed68.259s and65.049s and
reached the bounded-work transition; the third failed after3.184s. Across the
stage: **2 models, 0 trials, 0 accepted proposals**, with136.491s charged probe
work. Its feasible prefix0.4117950539 is incomplete science and must not replace
a14,400-second endpoint.

Both original SG optimizer seeds on J1 failed at this late event under the exact
same package. That establishes recurrence on J1; the compound guard still does
not identify which numerical inequality failed. The exact third-event solver
candidate and Jacobian are not retained. Do not infer a particular tolerance,
coordinate or physical constraint from the shared exception alone, and do not
claim a general rejection of physical continuation.

This removes the planned J2 seed replication and leaves no complete original
N/SG contrast. N has its two complete J1 seeds, which remain one topology.
Repaired SGR is a separately frozen changed policy: pair it only against initial
N/B on common complete J2/J3/J4, and never pool it with original SG repeats.
The replacement is already running; no additional replacement is authorized.

**38 files** were retained with matching remote/local SHA256: the complete
failed-stage inventory, runtime, trace, event records/arrays, lane control and
terminal rows, qualification/participant/driver logs and exact accounting.
Source, package, job identity, script, task and nonce match frozen deployment.
Accounting Comment is empty; its exact JobName and the immutable verified
identity ledger bind the nonce. No passing full-science validator is claimed.

[Complete R2 failed-stage retention](../../../run_data/final-four-20261001/failed-stage-retention/20261001T163908.571226Z/receipt.json),
[exact R2 terminal accounting](../../../run_data/final-four-20261001/failed-stage-retention/20261001T163908.571226Z/accounting.json),
[original scheduler/source snapshot](../../../run_data/final-four-20261001/observations/20261001T163750.967299Z.json),
[source-bound stages](../../../run_data/final-four-20261001/stage-snapshots/20261001T163826.881593Z/receipt.json).

## New accepted N result and timetable

**J2-N completed its full14,400-second horizon and validated**, loss
**0.39454621634321047**. Its six-file raw inventory is hash-retained and reproduces
under the exact frozen validator locally, with zero new Objective evaluations.
N advanced autonomously to J3 scoring at **18:36:06 Berlin**, expected four-hour
scoring finish **22:36:06**; validation follows. N/B J2 pairing awaits B's complete
validated endpoint. SGR J2 remains scheduled to score through19:56:15.

Accepted science now comprises J1-N, J1-B, J1-N-r2 and J2-N: **43 raw files**
retained across four completed arms. These do not constitute a finished panel.

[J2-N complete retention and reproduction](../../../run_data/final-four-20261001/stage-retention/20261001T163922.480646Z/receipt.json).

The preregistered conservative maximum75.714167GPUh remains unchanged. With R2
now settled, a tighter live upper bound is **232,837 GPU seconds /64.676944h**:
137,400 for the two remaining original lane ceilings +14,091 failed SG +28,966
failed R2 +240 original infrastructure ceiling +52,140 entire replacement.
This includes all failed usage; unused headroom grants no new launch authority.
