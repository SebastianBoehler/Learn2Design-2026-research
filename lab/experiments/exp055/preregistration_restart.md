# EXP-055R restart and breadth extension

Frozen after invalid EXP-055 attempt 001 and before any EXP-055R paid execution
on 2026-08-18.

The first EXP-055 seed-156 prefix completed its scored computation and checkpoint
but failed before atomic row persistence because a pre-feasibility diagnostic used
JSON `Infinity`. No canonical row was accepted and no tail ran. Preserve that
source fingerprint and every partial byte under `attempt-001-json-infinity`; reuse
none of its computation.

EXP-055R restarts all work from scratch with the corrected finite-or-null diagnostic
schema and durable per-stage runtime logs. The scientific protocol, selector, clocks,
actions, optimizer, and analysis remain unchanged. At the user's request, add fresh
topology seeds 160 and 161 as a parallel one-hour breadth extension. The complete
matrix is therefore seeds 156--161 under one new source fingerprint and one report.

- Main pod: seeds 156--159, hard 7,200-second provider window.
- Extension pod: seeds 160--161, hard 3,600-second provider window.
- Both pods use the exact same source and mounted result root.
- The former $4 balance reserve is explicitly waived by the user for this campaign.
- No additional action, schedule, learning rate, or mechanism may be added.
- EXP-055R remains descriptive and cannot mutate Codabench submission 48.
