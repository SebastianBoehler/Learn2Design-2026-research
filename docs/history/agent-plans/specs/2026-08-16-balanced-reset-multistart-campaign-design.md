# Balanced reset and multistart campaign design

Date: 2026-08-16

## Objective

Use at most approximately `$12` of additional RunPod spend to test two distinct
submission-clock optimizer hypotheses without treating Adam 0.2 as the final
algorithm:

1. translate the previously promising prefix-20/reset-60 mechanism to the
   strict target clock; and
2. test progressive multistart allocation as a materially different source of
   basin diversity.

Adam 0.2 is the paired control and safe incumbent, not the research conclusion.

## Operational boundaries

- Live balance at design approval: approximately `$22.52`.
- Hard balance floor: `$4.00`; never cross it.
- Campaign spend cap: approximately `$12`, including pod and arm overhead.
- Never touch `latenttrace` or its resources.
- Do not upload to Codabench or alter submission 42.
- Keep raw JSON authoritative. W&B is an optional mirror and must never block
  or replace local evidence.
- Every paid promotion requires a fresh live-balance and projected-cost check.
- Stop a failed branch; never tune its gate on observed seeds.

## Shared submission-clock contract

For both candidates, all target-dependent work occurs after
`objective.start_logging()`:

- topology access or processing;
- target-conditioned parameter generation;
- random-base generation;
- optimizer-state construction;
- basin scoring and selection; and
- resets or state transitions.

Only target-independent shape compilation and synthetic warmup may happen
before the scored clock. The control and candidate use the same primary random
base within each pair. Completed or active arms are never restarted.

Every result records the source fingerprint, primary-base hash, scored and wall
durations, finite/feasible status, feasibility fraction, evaluation depth,
quarter-clock loss curve, mechanism evidence, and W&B identity when available.

## EXP-041: strict-clock prefix-20/reset-60

### Candidate

Run clipped Adam at learning rate 0.2. At 20% of the scored clock, restore the
best finite feasible prefix point and reset Adam moments. At 60%, retain the
current parameters and reset Adam moments again. Preserve the best feasible
incumbent throughout.

This is a strict-clock reconstruction of EXP-029. Reusing EXP-029 output or
pre-clock target-derived state is forbidden.

### Five-minute gate

- Fresh seeds: 89-91.
- Order per seed: control, then candidate.
- Budget: 300 scored seconds per arm.
- Automatic early stop is permitted only after the candidate loses the first
  two completed pairs.

Promotion requires all of the following:

- candidate wins at least 2/3 pairs;
- candidate has the lower paired mean;
- every arm is finite, feasible, duration-valid, fingerprint-valid, and
  submission-clock-valid;
- primary-base hashes match within every pair;
- both reset events execute on every candidate arm; and
- a post-60% new best occurs on at least two candidate arms.

## EXP-042: progressive multistart

### Candidate

Use three independently generated random bases inside the scored clock. Spend
the clock through deterministic successive allocation:

1. scout each base for 8% of total time (24% total);
2. retain the two strongest basins using lexicographic finite-feasible loss,
   feasibility fraction, and deterministic basin index;
3. refine each survivor for another 13% (26% total); and
4. commit the remaining 50% to the stronger survivor.

Each basin uses clipped Adam at learning rate 0.2 and retains its own optimizer
state and best finite feasible incumbent. The final returned point is the best
finite feasible point across all basin histories. No selection threshold may be
changed after observing results.

### Five-minute gate

- Fresh seeds: 92-94.
- Order per seed: control, then candidate.
- Budget: 300 scored seconds per arm.
- Automatic early stop is permitted only after the candidate loses the first
  two completed pairs.

Promotion requires all of the following:

- candidate wins at least 2/3 pairs;
- candidate has the lower paired mean;
- every arm is finite, feasible, duration-valid, fingerprint-valid, and
  submission-clock-valid;
- primary-base hashes match within every pair;
- a non-primary basin survives the first elimination on at least two seeds;
- a non-primary basin supplies the returned incumbent on at least one winning
  seed; and
- all three basins receive their frozen scout allocation on every completed
  candidate arm.

## Conditional promotion schedule

### Stage 1: five-minute screens

Run EXP-041 and EXP-042 sequentially. Six arms per experiment produce 30 scored
GPU-minutes each. Validate and sync each raw result immediately.

### Stage 2: twenty-minute confirmations

Only branches that pass Stage 1 are eligible:

- EXP-041 passing seeds: 95-97, 1,200 seconds per arm.
- EXP-042 passing seeds: 98-100, 1,200 seconds per arm.

The method-specific mechanism conditions and common paired conditions remain
unchanged. A passing branch again needs at least 2/3 wins and a lower paired
mean. If both branches pass, run both confirmations if the live projected spend
remains within the campaign cap.

### Stage 3: final use of remaining budget

- If exactly one branch passes its twenty-minute confirmation, run a fresh
  30-minute paired gate on seeds 101-103.
- If both branches pass, select the branch with the more negative normalized
  paired effect, defined before Stage 1 as mean paired delta divided by the
  control mean. Confirm it for another 20 minutes on seeds 101-103.
- If neither branch passes, stop the campaign immediately.
- Do not launch a one-hour gate in this campaign block.

The Stage 3 gate retains the same candidate implementation and pass conditions.
No hyperparameter or allocation change is permitted between stages.

## Cost and runtime envelope

- Both five-minute screens: 1 scored GPU-hour total.
- One twenty-minute confirmation: 2 scored GPU-hours.
- Both confirmations: 4 scored GPU-hours.
- Final 30-minute confirmation: 3 scored GPU-hours.
- Alternate final 20-minute confirmation: 2 scored GPU-hours.

The worst authorized scored path is 7 GPU-hours. Expected setup and transition
overhead must fit within the approximately `$12` cap at the live A100 price.
Before every promotion, use the greater of observed per-arm cost and projected
full-stage cost; stop if completing the stage could violate the cap or `$4`
floor.

## Validation and artifacts

Before paid execution:

- focused clock-order regression tests pass;
- allocation/reset schedule tests pass using a fake clock;
- source fingerprints are frozen;
- runner resume behavior skips successful and active arms;
- gate reports are reproducible solely from raw JSON; and
- a short A100 mechanism smoke passes before campaign seeds are consumed.

For every completed stage, write a frozen gate report, execution journal, and
retrospective. Sync raw artifacts locally before stopping a pod. Stop the exact
Learn2Design pod when the branch closes, after verifying no evidence remains
remote-only.

## Success interpretation

A pass authorizes the next frozen stage only. It does not prove hidden-topology
superiority or authorize a Codabench upload. A failure rejects the exact tested
mechanism and allocation, not every possible reset, multistart, or non-Adam
optimizer.
