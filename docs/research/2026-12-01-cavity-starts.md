# Cavity-mirror transmission starts

DX1's cold and constructed starts stayed above the deep library family. Its
constructive template used low-transmission mirrors to form arm cavities. This
screen asks whether sampling across those transmission scales lets the existing
global race reach deeper feasible basins without a topology-specific template.

Build with `python -m lab.r2.build_cavity_starts <new-output.py>`. It verifies
the frozen BASE hash and inserts one call before BASE chooses its pool.
The candidate remaps the noncentral mirror reflectivities of the last 128 of
256 fresh starts. The map is log-uniform from 1 to 1e-5 in normalized
transmission. It preserves the donor rows, other fresh rows, beamsplitters,
tunings, random draw sequence, race schedule and refinement budget.

Candidate SHA-256 is `eca65f792cd787df659f517271a4fa9a8095a768cb0447cbc8dcdcb38818d041`.
Start with `r3-c2`, `r3-c8` and `fx-c3` (optimizer seed 1, same topology seeds
as lab dev, 1,200 objective seconds) on Leonardo A100. Pair with recorded BASE
on the same cluster. The pilot checks successful evaluation and mechanism
activation. It cannot establish an effect over three topologies.

Replaying the frozen cap with the donor counts in the earlier recorded results
predicts 74, 79 and 61 modified rows in the three 1,024-start pools, respectively.

If the pilot completes cleanly, screen the remaining dev cases with recorded
BASE, keeping effect and null reports specific to each cluster. Use the existing
20-minute feasible-loss and valley gates before launching a fresh confirmation.
Retain the probe, result and endpoint records under the lab batch paths.

Use the existing campaign allocation caps. The Leonardo lane uses
`aifac_p02_1675` and `boost_usr_prod/normal`. Any ML Cloud transfer needs the
separate ML Cloud preflight before dispatch.

## Pilot readout

All six Leonardo jobs completed with the expected method hashes and topology
and optimizer seeds. The logs show the transform ran on all three candidate
cases. Candidate minus BASE feasible loss at 1,200 seconds was −0.065 on
`r3-c2`, −0.006 on `r3-c8` and −0.025 on `fx-c3` (mean −0.032). This verifies
the pilot and triggers the remaining-case screen. The nine remaining cases
provide the gate readout. The three pilot cases are descriptive.

All three endpoints occupy the same power-routing basin as the paired BASE
endpoint under the standard overlap rule. Overlap was 0.978, 0.921 and 0.844
in the same case order. The pilot shows better within-basin loss. The
remaining cases will test whether the effect holds and whether the start
change reaches new basins. The diagnostic is retained in
`.journal/cavity-starts-20261201/pilot-basins.json`.

Raw batches are `b087-i054-screen-leo` and `b088-i000-screen-leo` under the
lab's `raw/` directory. Slurm IDs in the same case order were `65832529`,
`65832536`, `65832537` for the candidate and `65832539`, `65832541`, `65832573`
for BASE.

The remaining-case batches are `b089-i054-screen-leo` and
`b090-i000-screen-leo`. Compare them using recorded BASE. These batches and
the pilot contain different case keys, so they do not supply a same-setting
BASE-rerun valley null. If the primary loss screen is level, the valley route
to advancement requires a matched recorded null before a gate can pass.

## Nine-case screen readout

All nine candidate and nine recorded BASE jobs completed on Leonardo. Job
IDs, seeds and method hashes matched the run registry, and candidate logs
confirmed the transform on every case. Candidate minus BASE mean feasible
loss at 1,200 seconds was +0.017 (95% bootstrap interval [−0.045, +0.089],
four of nine deeper). At 300 seconds it was +0.039 [−0.009, +0.094], with
two of nine deeper. The largest loss was +0.255 on `r3-c3`. The negative
pilot mean did not carry over to the screen.

Six endpoints stayed in their paired BASE basins. The other three moved to
shallower basins. Same-basin polish contributed −0.029 [−0.056, −0.002] and
basin changes contributed +0.046 [0.000, +0.103] to mean loss. The CLI gate
reports pending because there is no matched recorded BASE rerun. The basin
interval already misses the requirement for a negative upper bound, so the
idea is closed at this horizon without a BASE rerun or fresh confirmation.

Raw batches are `b089-i054-screen-leo` and `b090-i000-screen-leo`. The
validated per-job output hashes and score are retained in
`.journal/cavity-starts-20261201/screen-receipt.json` and
`.journal/cavity-starts-20261201/screen-score.json`.
