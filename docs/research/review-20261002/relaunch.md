# Two additional lanes: completed and retained

Closed October 3, 2026 after terminal retention. The user requested both missing lanes
at about 11:26 and approved a 03:00 Berlin hard finish on October 3 at about 11:37.
**All nine science arms and three qualifications are complete, retained and
reconstructed with their own frozen validators.** SGR wins both fresh cases:
mean SGR0.0372242839, N0.0565244128, NP0.1179309155. Selected J2 remains
separate. [Final report](final-results.md) and [complete fresh comparison](fresh-progress.md)
retain the performance and mechanism distinction. All exact jobs are terminal.

The new GPU scripts exclude `galvani-cn213`; the original N job on that node
completed unchanged. The same exclusion resolved a pre-Objective no-device error
in the September 29 supplemental campaign. Today's fresh infrastructure and
participant CUDA captures pass on other nodes. This restores operational device
visibility; it does not prove a hardware, ordinal, cgroup or binding root cause.
Exact N/SGR/NP algorithm ZIPs, scientific contexts/seeds, full 14,400-second science
horizons and runtime policy remain unchanged. All new infrastructure/participant
entries retain selected GPU masks and cgroup/affinity evidence before CUDA.

## Exact registrations

| Campaign source | Job | Actual state at this update |
|---|---:|---|
| Original N | 2934118 | COMPLETED0:0 at22:59:33; all three science arms retained/validated; K3 loss−0.0744580222 |
| Device-exclusion manager | 2934201 | COMPLETED0:0 October 3 00:01:55; terminal outcomes retained |
| Device-exclusion infrastructure | 2934202 | Completed0:0;10 GPU seconds; passed CUDA gate |
| Device-exclusion SGR | 2934203 | COMPLETED0:0 October 3 00:01:45; all three arms retained/validated |
| Device-exclusion NP | 2934204 | DEADLINE at 11:35:03; never allocated or evaluated |
| Later NP manager | 2934207 | COMPLETED0:0 October 3 00:10:55; terminal receipts retained |
| Later NP infrastructure | 2934208 | Completed0:0; passed CUDA gate |
| Later NP | 2934254 | COMPLETED0:0 October 3 00:10:50; all three arms retained/validated |

Device source: `b8756027857a5627f6cd64251c7d2ef67f9c0e9c86be97e1ef82aa1545f59bcb`.
Later NP source: `b67e00376d1571a612a3966502937d80197d443b31c2cb8a350f71a106330340`.
Target remains SSHmlcloud-galvani, cluster galvani, user gfh527, account gehler,
partition a100-galvani, QOS normal. Exact source/nonce/cluster/user ledgers were
read back before release and observation. New backend receipts identify actual
allocated GPU UUIDs on cn225/cn240. No unrelated job was adopted or inspected.

The earlier12:21 infrastructure queue estimate changed:2934202 actually ran at
11:33:03. It was already complete when the user approved stopping that pending
job, so no cancellation occurred. SGR had admitted before 11:35; NP did not.
Only NP was subsequently launched under the later window. The separately prepared
late **two-lane** source `7a656a6ab979c55e19a8d93c835df367786cc05ae6ae24a50e972b96cb9b7ac4`
remains unlaunched and unauthorized; it must never duplicate healthy SGR.

N/SGR allocations each reserve51,900 GPU seconds. Later NP reserves 51,900 plus
at most240 for its own infrastructure. Earlier settled failures/infrastructure
consume 44 seconds, including the successful device-exclusion gate; expired NP
usedzero. Conservative aggregate ceiling **155,984 seconds =43.328889 GPU hours**,
within the approved 60 hours. This envelope includes the later infrastructure's
maximum, not an estimate of its final accounting. Peak science GPUs: three.

SGR ended October 3 00:01:45, before its01:58:25 allocation limit and02:00
hard finish. NP ended00:10:50, before its02:03:54 limit and03:00 hard finish. Its own latest admission was12:35; it admitted at 11:38:54. N actually
ended October2 22:59:33, before its October3 00:56:31 limit. All three full rounds remain unchanged; own validation gates still
control succession and stop each lane on failure. No automatic retry is enabled.

## Receipts and checks

- [Current device-exclusion observation](../../../run_data/october2-20261002/observations/device-relaunch-current.json).
- [Current later NP observation](../../../run_data/october2-20261002/observations/late-np-current.json).
- [Allocated participant GPU readback](../../../run_data/october2-20261002/new-lane-runtime-readback.json).
- [Device launch receipt](../../../run_data/october2-20261002/device-relaunch-observer/launch.json).
- [Later NP launch receipt](../../../run_data/october2-20261002/late-np-observer/launch.json).
- [Successful infrastructure and expired-NP retention](../../../run_data/october2-20261002/device-retention/hashes.json).
- [Full audit:2075 passed](../../../run_data/october2-20261002/late-np-observer/audit-tests.txt).
- [Later NP/observer/placement focused checks](../../../run_data/october2-20261002/late-np-observer/focused-checks.txt).

All15registered jobs and their exact queues are now terminal/empty. Terminal
retention includes all four source-bound managers and infrastructure receipts.
Actual use is134,952 GPU seconds =37.486667 GPU hours. Monitoring ends after
retained closure; it cannot launch new resources. [Updated round schedule](schedule.md). All earlier failures and frozen
sources remain preserved. Submitted366 remains unchanged.

[Closed SGR qualification: remote/local hashes and frozen-validator replay](../../../run_data/october2-20261002/device-qualified-retention/closure.json).

[Closed NP qualification: remote/local hashes and frozen-validator replay](../../../run_data/october2-20261002/np-qualified-retention/closure.json).

[Completed N J2, retained raw and updated curves](j2-progress.md).

[Final control retention](../../../run_data/october2-20261002/final-retention/closure.json) and
[all15exact terminal accounting rows](../../../run_data/october2-20261002/terminal-accounting.json).
