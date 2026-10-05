# October 3 deployment and prepared correction

Actual initial submission at October3 02:10Berlin: the durable launch task
succeeded and released all four CPU managers with source
`1d484a5a6b1006a5ef7dceb23ff7916eb14ed3fbea35330f0c86e5b137009195`.

| Kind | Exact Galvani job | Observed state |
|---|---:|---|
| W1 manager | 2937147 | FAILED, exit1:0 after2s |
| W2 manager | 2937148 | PENDING, October4 00:00 eligibility |
| W3 manager | 2937149 | PENDING, October5 00:00 eligibility |
| W4 manager | 2937150 | PENDING, October6 00:00 eligibility |

User `gfh527`, account `gehler`, partition `a100-galvani`, QOS `normal` are
verified by immutable controller ledgers, live scontrol and exact accounting.
[Launch receipt](../../../run_data/october3-20261003/launch/launch-result.json).
[Verified observation](../../../run_data/october3-20261003/observations/confirmed-manager-failure.json).
[Retained logs and controls](../../../run_data/october3-20261003/failed-launch-retention/receipt.json).

The first manager failed before infrastructure or GPU admission. The held-submit
controller creates result_path.parent. The manager's exist_ok=False then rejected
that empty directory. The initial local fixture omitted this real producer action,
so35 narrow tests,2118 full tests and independent static/frozen reviews missed it.
This is a controller/manager seam defect, not a scientific-method failure.
No GPU allocation/science/qualification was submitted and GPU cost is0s.
No automatic retry/replacement or cancellation occurred.

Future-only correction accepts the controller-created empty directory and rejects
any existing execution evidence. The regression now creates the actual result
parent before invoking the manager. A second regression preserves duplicate-run
rejection. Forty-three focused tests pass after correction, including recovery
and shared observer checks. The initial full audit remains2118passed; the small
correction has the narrow required check rather than an implied full rerun.

Fresh corrected control/source identity:
`2c174791328f1f9dbf1a73d4b55821d6576754f3b46197d8547727e117b6efbc`.
[Prepared correction](../../../run_data/october3-20261003/corrected-proposal.json).
[Corrected manifest](../../../run_data/october3-20261003/corrected-v3/source-manifest.json).
It retains the same64 full science arms/16topologies and311.266667GPUh maximum,
with fresh campaign/root/nonces. Its authorization.json was false while awaiting approval. The human subsequently
approved the exact cancellations and corrected relaunch; [the new deployment](relaunch.md)
is running with fresh identities. The three old pending managers are now cancelled.
Original frozen source and all existing scheduler identities remain preserved.

The live accounting capture also showed Comment empty. The shared controller
requires JobName==submission_nonce, and accounting retains JobName. The new
observer checks that exact128-character JobName plus full cluster/user/account/
partition/QOS ownership; live scontrol independently checks Comment. It does not
substitute an unverified empty field or ignore an identity mismatch.
