# Round 3 final review: keep N (submission 366)

September 30, 2026, approximately 06:25 Europe/Berlin. The complete fresh evidence
supports keeping the exact unchanged N already submitted as **366** at the user's
request. N wins both original S/N/R cases and all three common N/R cases, including
the supplemental F3. No further upload, retry or compute is authorized by this
decision. Official hidden evaluation and A100-to-H100 transfer remain unverified.

## Original frozen two-case S/N/R panel

| Feasible loss, lower is better | S | N | R |
|---|---:|---:|---:|
| F1 | −0.1642674522 | **−0.3980800109** | 0.0033944974 |
| F2 | 0.3494340149 | **0.3210297116** | 0.3235969838 |
| Equal-case mean | 0.0925832814 | **−0.0385251497** | 0.1634957406 |

N improves the original mean over S by **0.1311084310** and over R by
**0.2020208903**. Leaving either case out preserves N's first place. R improves
on S only on F2; its mean is 0.0709124592 worse than S. This fresh panel does not
confirm the earlier selected deadline panel's R nomination. The
[original results](2026-09-30-round3-original-results.md) preserve per-case paired
deltas and exact source-bound receipts.

## Supplemental three-case N/R comparison

F3 uses the previously drawn unused context (topology seed **538265998**, optimizer
seed **929103**, base hash `30b00e6682280419658dddc89b5fcf7bc98a53c6a06b10ec8083c66bc8c995f1`).
The supplemental panel was chosen **after F1**; it is an adaptive extension, with
no F3-S arm and no imputed S score. It retains the exact same N/R ZIPs and horizons.

| Feasible loss | N | R | N minus R |
|---|---:|---:|---:|
| F1 | **−0.3980800109** | 0.0033944974 | −0.4014745083 |
| F2 | **0.3210297116** | 0.3235969838 | −0.0025672722 |
| F3 | **−0.0354388265** | 0.1525389467 | −0.1879777732 |
| Equal-case mean | **−0.0374963753** | 0.1598434760 | **−0.1973398513** |

| Leave one case out | N mean | R mean | First |
|---|---:|---:|---|
| Omit F1 | 0.1427954425 | 0.2380679653 | N |
| Omit F2 | −0.2167594187 | 0.0779667221 | N |
| Omit F3 | −0.0385251497 | 0.1634957406 | N |

The mean advantage does not depend on retaining any single case. F2's N/R
difference is small; this single-seed evidence does not measure its repeatability.
Whole-policy endpoints support the candidate decision, not a causal explanation
of refinement or a prediction of hidden leaderboard rank.

## Completion and provenance

Exact supplemental allocation **2927241** on **galvani-cn226** ran from September
29 **21:56:17** to September 30 **06:05:19 Berlin**, **COMPLETED 0:0**. Its unused
hard limit was **07:11:17**. Both arms passed on-node and retained frozen-source
local validation, including zero-entry-evaluation markers, exact source/assignment,
raw trace endpoint reconstruction, complete scored horizon and policy identity.

| Arm | Actual scored start, Berlin | Returned scored seconds | Participant wall seconds |
|---|---|---:|---:|
| F3-N | September 29 22:00:31.819639 | 14,400.997052 | 14,655.407829 |
| F3-R | September 30 02:05:11.935766 | 14,400.318540 | 14,675.223115 |

F3 ran N then R sequentially on GPU
`GPU-46f0a8c3-3fe0-2a38-2f00-8bb8f45d5b97`, CPU affinity **26,27,58,59**,
4 CPUs and 32GiB requested memory. All science runtime compatibility fingerprints
match `f53f0f1e711a45f715be48d8a1a74e0e3d3869f4bf177a61c48be721e4dd97d8`.
Original S/N/R ran on cn221/cn226/cn213 with different affinities and starts.
Matching compatibility and constant within-lane GPU identity do not eliminate
cross-node, shared-load or sequential-order timing confounders.

Original allocated usage was **90,711 GPU-seconds**. Supplemental allocation used
**29,342**, plus **13** qualification seconds, totaling **29,355**. Combined actual
usage is **120,066**, below the authorized **141,600**; peak four GPUs. All eight
science arms ran their full 14,400 scored seconds, with no scientific retries.

## Evidence and decision identity

- [Machine-readable separated panels, sensitivity and provenance](../../run_data/round3-preparation-20260929/final-candidate-summary-20260930.json).
- [Separated comparison figure](../../run_data/round3-preparation-20260929/analysis/final-panel-20260930/final-panel.png), with PDF/SVG and plotting source alongside it.
- [Original retention closed](../../run_data/round3-preparation-20260929/campaign-galvani-independent/retention-original-closed.json): 147 final files.
- [Supplemental retention closed](../../run_data/round3-preparation-20260929/campaign-galvani-fourth-device-fix/retention-supplemental-closed.json): 38 final files, locally verified and remotely reverified; controller/driver/terminal accounting retained.
- [F3-N immutable validation](../../run_data/round3-preparation-20260929/campaign-galvani-fourth-device-fix/retained/pair/F3-N-local-validation.json), [F3-R immutable validation](../../run_data/round3-preparation-20260929/campaign-galvani-fourth-device-fix/retained/pair/F3-R-local-validation.json).
- [Exact submitted manifest](../../submissions/current/manifest.json), [submission receipt](../../run_data/round3-submission-N-20260930/portal-submission-366.json), [upload decision and static validation](2026-09-30-round3-N-submission.md).

Submitted N ZIP SHA256 is
`3a12230a9f149048fdf963b98a527f5e7787a808b8da8e7cba6f6b6b075c2e96`.
Its portal receipt was **Submitting**, with no score; this final review does not
claim a subsequent portal state. Submission 213 and all earlier source/raw remain
preserved. The campaign heartbeat ends after delivery of the completed review.

Repository verification passed **1,812 tests** (three warnings), artifact and
doctor validation, current campaign audit, compile checks, documentation links and
`git diff --check`. [Final audit receipt](../../run_data/round3-preparation-20260929/final-campaign-audit-20260930.json).
