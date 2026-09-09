# EXP101: two small wins, frozen advancement gate fails

Validated September 9, 2026, approximately 04:52 CEST. Both same-allocation
four-hour pairs completed successfully: job2860586 at04:33:33 and job2860590
at04:34:28. Lower feasible loss is better.

| Topology | Native reference | Logit geometry | Geometry minus native |
|---|---:|---:|---:|
| 377 | 0.16893837690835017 | 0.16394444169521927 | -0.004993935213130907 |
| 379 | 0.4275909632949278 | 0.41416791522492497 | -0.01342304807000283 |

Mean delta is -0.009208491641566868, a 3.08736% reduction in the paired mean.
Both directions favor geometry, but the frozen gate required both wins AND mean
delta <= -0.02. **The advancement gate fails.** Do not lower the threshold,
nominate a candidate, or tune a nearby variant in response to these results.

The one-hour mean delta was approximately -0.03685 and the two-hour mean delta
approximately -0.02289. The smaller final gain illustrates why intermediate
checkpoints cannot replace the four-hour endpoint. These two reused development
topologies do not establish generalization or a leaderboard improvement.

## Evidence and mechanism interpretation

Each raw result passed its own archived validator, finite feasible minimum,
clock/count, identity/runtime and source-fork checks. The complete actual NPZ
arrays were hash verified. Both methods used exactly the same 1024 candidates
within each pair; selected starts differed. Merits and feasibility matched
exactly. Screen losses matched exactly for377;379 differed in three entries,
with maximum absolute difference8.881784197001252e-16. Matching initial pools
does not imply identical optimizer states or trajectories.

The intervention changes which starts receive refinement and produced modest
endpoint improvements in this comparison. It does not establish the required
effect size, a learned search policy, or sufficient evidence for submission.
The public proposal/refinement portfolio remains attributed to its source.
Small patch size is not itself the reason for the failed scientific gate.

Authoritative retained validation pointers:

- `run_data/round2/completed-arms-20260909-0451.json`
- `run_data/round2/exp101-paired-terminal-20260909-0451.json`
- Each exact deployment's `capture-20260909-0451/hashes.json` and raw files.
- Each deployment's `terminal-validation-20260909-0451.json` and
  `cleanup-20260909-0453.json`.

## Closure and remaining schedule

Both smoke/science lifecycles and detached observers passed. All45files per
deployment were retained locally. Fresh successful accounting, owned-user queue
exclusion, archive/file hashes and exact-root ownership were checked before
removing the two successful remote roots. Permanent nonce tombstones remain.
Actual science allocation seconds were29494 and29498; smoke elapsed0 each.

Already scheduled native383 job2860595 started04:35:06, and native384 job2860597
started04:36:36. Both are actively scoring with their own source, base/seeds,
zero-evaluation entry and runtime gates validated in
`run_data/exp102/start-validation-20260909-0451.json`. Expected endpoints remain
08:45–09:05 CEST. Native383 will complete the already-started fresh comparison
against the retained geometry383 loss0.39725263423838003;384 extends reference
breadth. Neither is untouched final confirmation.

Morning review remains around09:00. Geometry384 remains unsubmitted/deferred;
there is no scheduled13:15 finish. Preserve the40scienceGPUh confirmation reserve,
submission48 and the requirement for an identifiable validated contribution.
