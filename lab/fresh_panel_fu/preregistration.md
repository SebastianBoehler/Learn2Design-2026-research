# FRESH-PANEL-FU-001: two existing challengers on four public cases

Frozen September 27, 2026 before any F/U scoring. The user authorized four
concurrent serial Galvani lanes, two 14,400-second runs per lane, using the
four already retained S controls and explicitly **no new control runs**.
This is an adaptive cross-topology development comparison: the methods were
chosen after inspecting S/H on these cases. Four-case mean and worst harm
measure cross-case behavior here; they do not estimate the hidden Round 3 mean
without an untouched follow-up and H100 transfer check.

## Question and choice

The previous H policy improved S on lanes 0/2 but harmed lane 3; H3's
near-complete curve suggests harm but failed final JSON serialization. H's
locally accepted feasible power moves did not predict its four-hour endpoint.
The earlier H425 result was one-case evidence against contemporary native,
not a robust S comparison. Tonight test two **unchanged, existing** policies:

- `FIXED_U`: fixed proposal initialization with its existing search policy.
  It was strong on older 423/425 but lost to native on fresh 427.
- `FAITHFUL_DONOR`: protected proposal policy with alternating exact donor
  births and perturbed births. Its 423/426 gains versus its contemporary P
  parent did not beat the strongest retained four-hour references.

Do not tune either method to the four new S/H outcomes. Their contrast asks
whether a different use of donor starting regions or donor continuation
changes the full search trajectory and reduces mean feasible loss versus the
submitted S policy. This is a whole-policy comparison, not a causal isolation
of a single mechanism. The user may later choose a separate S-plus-power
ablation if raw lineage supports it; none is introduced tonight.

## Exact registered comparison

Use the exact topology, optimizer and proposal seeds and base hashes for lanes
0–3 in [bases.json](../fresh_panel/bases.json). In each lane run U first, then
F, both for 14,400 scored Objective seconds on one A100. The assignment is
fixed by `protocol.py`, index `2*lane` for U and `2*lane+1` for F. The order
protects coverage of U if the more complex F arm fails. All eight science
arms are challengers; no S, native or P controls are rerun.

The retained S endpoint and `result.json` hash for each matching lane are
frozen in [controls.json](controls.json), with original
[S raw/terminal receipt](../../run_data/fresh-panel/failure-retention-20260926.json).
The old S Slurm states were `FAILED` only after complete scoring because its
post-run validator requested a nonexistent base field. Its four 14,400-second
curves passed an independent source/base/clock/raw audit and later corrected
validation. Cross-allocation full runtime fields are descriptive, not an exact
replay claim. The H endpoints and provisional H3 curve are secondary context,
not primary controls.

Primary endpoints are `U−S` and `F−S` best logged physically feasible loss
inside 14,400 seconds, lower better. Report all eight per-case differences,
equal-case means, worst harm, win counts and complete curves. Secondary
mechanism checks: U proposal/selected-start identity and feasible progress;
F exact/perturbed donor-birth counts, accepted lineage, feasible progress and
late improvements. A local donor event is not an endpoint gain. Any failure
keeps raw and is reported as failure, not replaced by a curve endpoint.
No automatic promotion, Codabench change or hidden-score claim is authorized.

## Execution and retention

Use only `mlcloud-galvani`, cluster `galvani`, user `gfh527`, account `gehler`,
partition `a100-galvani`, QOS `normal`. Four serial lanes, each
zero-Objective smoke→U full→zero-Objective smoke→F full through exact `afterok`
dependencies; at most four new one-GPU jobs concurrently. Each full job
requests 04:35 wall time, four CPUs and 32 GiB; each smoke requests five
minutes. Maximum requested allocation is 37h20m GPU time across eight full
and eight smoke envelopes. Actual scored time is eight hours serial per lane,
plus warmup, finalization and queue delay, so completion by 09:00 Berlin is
an aim rather than a guarantee. Never shorten a run to meet the clock.

Prelaunch must pass the actual zero-evaluation base/validator contract, source
fork checks, local control-plane tests and a frozen source manifest. Capture
current identity, association, partition, fair share and capacity on the exact
cluster before held submission. Keep private 0700 directories and no-clobber
source/job ledgers. No automatic retry, requeue, unrelated-job action, remote
cleanup or Codabench action. For every terminal outcome, retain complete raw,
allocation logs, exact Slurm accounting, source/assignment/base fingerprints,
file hashes and validator state. A finalization error preserves the curve but
does not count as a validated endpoint. The failure of one `afterok` chain
blocks only that lane's successor.

## Decision after the panel

First report the eight source-bound outcomes and compare both methods to S;
also compare U/F with each other and the three valid H endpoints. A lower mean
on these four inspected cases is useful adaptive cross-topology evidence. Check
worst-case harm and whether a favorable mean is driven by one late outlier.
Use that evidence to choose a single frozen candidate for an untouched public
comparison before any submission decision. Retain the submitted S artifact
until a stronger, contract-matched improvement is shown.
