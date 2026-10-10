# Gap-fill audition diagnostics, October 10 evening

At **22:34 Berlin**, eleven 2100-scored-second diagnostics are retained and verified.
They used the11 GPU slots left free beside the24 corrected C/R/CR science workers.
They measure **library audition admission and package engineering** for the proposed
overnight Option A. They are not four-hour evidence. The 2100 s endpoints are not
performance comparisons. Submission449 stays current.

## Execution and outcomes

The human requested the gap fill at ~21:12 Berlin; the Cowork session froze the
portfolio and preregistered readouts R1–R4 before launch. Deployment
`day-review-20261010-gapfill-82d36382` copies the corrected-99c758f6 worker repo
byte-for-byte. Only its validator copy registers MAL4-union216/MAL5-old as
unchanged packaged optimizers. Infra gate2954558 completed0:0 with zero Objective
calls. Jobs2954562–2954564 and2954566–2954573 all started21:37:09 and ended
22:16–22:18. Job12 (MAL4-old T321114008) was never submitted: no slot remained
under the36-job cap. No existing job was touched.

**Slurm outcome:** jobs01–02 COMPLETED0:0 with frozen semantic verdict `qualified`.
Jobs03–11 are **FAILED1:0** and remain so. Every payload returned `status: success`
with a full history. The failure came afterwards, in the in-allocation verifier.
`qualification_evidence.qualification` hard-codes the engineering seeds
(375474331, 2026101003) and rejected every other context. We missed this when
reusing the qualification path for diagnostic contexts.

**Local diagnostic (separate receipt):** this check reuses the same deployment
verifier, skipping only that one seed assertion. Instead it requires result,
manifest and plan seeds to match. All11 pass full-history, runtime, package and
feasible-receipt checks. Controls01–02 reproduce their frozen `qualified` verdicts.

## Preregistered readouts

| Readout | Result |
|---|---|
| R1 union coverage | **6/6 predicted contexts pass**. Union admits all predicted old-only entries on 5/6 and 2/4 on T1733771593. T1649665822/T1454940269 had no prediction. |
| R2 audition cap | **3/3 rungs on all 10 union runs**. Spent 1510–1784 s of 1800 s. T375474331 is tight: 1780/1784 s at both optimizer seeds. |
| R3 engineering | MAL5-old and MAL4-union216 run end-to-end with finite feasible endpoints and full histories. Frozen verdict on T375; diagnostic verdict elsewhere. |
| R4 reproduction | Exact ordered slots differ, so the preregistered list test is False. The **admitted set is identical (16/16)** to the four-hour MAL4-old run on T1171731913. Only two adjacent rank pairs swap. This is one context. |

The union's admission on T1171731913 equals old MAL4's, except that one v4-only
entry replaces one corpus start. Under the preregistered decision rule
(`coverage_restored`), union four-hour arms test a live mechanism. Before ranking,
charge the near-cap audition time on T375 as a cost. None of this shows that the
restored entries improve four-hour endpoints. That remains the Option A question.

Evidence: [launch receipt](../../../.journal/day-review-20261010/gap-fill/LAUNCH.json),
[retention with exact remote hashes](../../../run_data/day-review-20261010/deployments/day-review-20261010-gapfill-82d36382/retained/RETENTION-20261010T203337Z.json),
[diagnostic verdicts](../../../run_data/day-review-20261010/deployments/day-review-20261010-gapfill-82d36382/retained/DIAGNOSTIC-VERDICTS-20261010T203345Z.json),
[readout](../../../run_data/day-review-20261010/deployments/day-review-20261010-gapfill-82d36382/retained/gap-fill-readout.json)
(sha256 0441135224d2f23f…),
[predictions](../../../.journal/day-review-20261010/gap-fill/predictions.json).
