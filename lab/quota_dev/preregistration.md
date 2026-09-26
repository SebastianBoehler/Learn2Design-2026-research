# QUOTA-DEV-001: three measured-case Q arms

September24, 2026. The user changed the experiment sequence after the
NEXT-SEARCH-001 mechanics pilot began but before any of its six full arms ran.
The twelve dependent science/smoke jobs were exact-ID cancelled at zero runtime;
their terminal [receipt](../../run_data/next-search/pivot-cancellation-20260924.json)
is retained. Pilot2912339 continues as a Q425 mechanics test only. The untouched
427/428 cases remain reserved for a later generalization study.

## Question and exact development cases

Does the new origin-stratified admission policy Q improve the complete four-hour
endpoint on cases where we already measured native N and fixed-proposal U, while
retaining the fixed policy's423/425 gains and reducing its426 harm? Compare Q
with U and N over all three cases. Compare with submission213 S only on425/426;
there is no matched S423. All earlier controls are single-seed historical A100
results, not contemporaneous randomized arms. The evaluator, packages, scientific
configuration and seeds match; GPU UUIDs and runtime fingerprints may differ.

| Q arm | Topology | Optimizer seed | Proposal seed | Expected public base hash |
|---|---:|---:|---:|---|
| 0 | 423 | 200105 | 201105 | `9424a604bbd916215b980fc5189d46ebb25834b12d9ace187f79dcf4de8bf89a` |
| 1 | 425 | 200107 | 201107 | `1df504304515379a350dbe601c2ccf6bdc6e347e69441a788fcde8b29edd4c6b` |
| 2 | 426 | 200108 | 201108 | `138a07c7c6025007af3ac71f37ae890ab32fc6cab5e2cb0c6e9bffd00666031d` |

Q itself is frozen in `lab/next_search/{selection,policy}.py`: the exact U
original1024 screen and8192 fixed scored proposals; four original starts plus
three per proposal origin, with a256-original/192-per-island1024-point reserve;
then the unchanged native U local executor until14,400 scored seconds. All true
merits, feasibility logs and origin indices are retained. Pilot mechanics must
show complete proposal work and quota reconstruction before full arms can run.
No new target-instance information is used before logging. The original full
Q/S/U plan remains historically frozen; this campaign wraps the same Q policy
without editing its bytes.

## Three-lane full-budget schedule

SSH `mlcloud-galvani`, cluster `galvani`, Slurm user `gfh527`, account `gehler`,
partition `a100-galvani`, QOS `normal`. One A100, four CPUs,32G and04:35
allocation per full Q arm; 14,400 scored seconds per arm. Each arm has a separate
five-minute zero-evaluation infrastructure smoke. All three smokes depend via
`afterok` on exact completed Q pilot2912339; each science arm depends on its own
smoke. Thus at most three science GPUs run simultaneously. The three full arms
need at least04:35 after the pilot/probes plus queue margin; no second wave is
implicitly authorized or silently substituted. No automatic retry, heartbeat,
competition upload, released-job cancellation or remote cleanup.

Record original screen, proposal arrays, quota indices, handoff pool, selected
starts, sparse evaluated-coordinate/gradient snapshots, full Objective curve,
source/runtime/Slurm identities and terminal accounting. A case is valid only if
all8192 proposals and full scored horizon finish, quota reconstruction and
feasible endpoint checks pass, and the exact base/source match. Failed mechanics
stay failures; do not recast them as bad-loss measurements or auto-replace jobs.

Report paired Q−U and Q−N per case and equally weighted across three cases;
report paired Q−S only across425/426. As a **development signal** worth taking to
untouched cases, look for Q's mean against U and S at most−0.01 and worst harm
against either at most+0.03, with complete valid feasible arms. Report N deltas
without hiding adverse cases. These thresholds are a practical filter, not
statistical significance, algorithm-family rejection, submission authorization,
or a claim about hidden ten-topology mean/H100/rank. Even a good result requires
fresh, wider confirmation before any submission change.
