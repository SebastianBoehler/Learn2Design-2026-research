# Current official contract and public target

Checked October 10, 2026, approximately 08:17 CEST. This review used public
GitHub data and local retained files. It performed no cloud or portal action.

## Verified identity and coverage

Current upstream `main` is
`1dc4d6e7d0ff656555f48bcf3c22a4d284779386`. All **409 files** listed in the
retained Round 3 download manifest match both their recorded Git blob identities
and the current upstream tree. The tree was complete, not truncated.
The contract files and consolidated CSVs were separately downloaded and checked
against that tree. The [verification receipt](../../../.journal/day-review-20261010/official/verification.json)
records exact URLs, hashes, current commit and each file check.

The ten key [handoff inventory](../../../.journal/day-review-20261010/inventory.json)
files also rehash without change, including the original Claude transcript.
The [input verification](../../../.journal/day-review-20261010/input-verification.json)
keeps this check separate from scientific endpoint validation.

## Rules that affect the proposed experiments

The [official submission rules](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/1dc4d6e7d0ff656555f48bcf3c22a4d284779386/docs/submission.md)
permit public data, pretrained assets, alternate initializers and pip dependencies.
Submission code must use the supplied Objective. Direct simulator imports,
private-topology knowledge and lifecycle bypasses are prohibited.

The scored clock runs for 14,400 seconds after `start_logging()`. Candidate
generation, audition, optimizer work, custom evaluation compilation and logging
after that call all consume the budget. Documented public context and supplied
Objective warmups can be used beforehand; custom raw-callable acquisition cannot.
Total participant container runtime is limited to 4 hours 30 minutes.

The official allocation is one H100 SXM5 80 GB, 16 vCPUs, 128 GiB RAM and
40 GiB SSD. Our A100 evidence needs a separate H100 transfer check.
Published batch scaling is a measurement, not a fixed API batch cap.
No mandatory win count, omission-sensitivity veto, Adam requirement, chain count
or donor-library limit appears in these contracts.

The [official scoring rules](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/1dc4d6e7d0ff656555f48bcf3c22a4d284779386/docs/scoring.md)
select the minimum logged physically feasible loss within the budget, then
average the ten topology results equally. A run without feasible output uses
the organizer's same-topology random-search replacement. Local infrastructure
failures cannot be assigned an invented score or silently removed.

Our proposed mechanism checks may use recorded states and public parameter
roles. A deployable algorithm must infer its choices from public context and
charged observations on its target; exposed-case interventions are diagnostics.
Rotating offline donor records does not authorize modifying the supplied target.

## Public competitor target

The complete [Round 3 leaderboard](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/1dc4d6e7d0ff656555f48bcf3c22a4d284779386/competition_data/round3/leaderboard.csv)
has 67 participants. `judewallis` is first at **−0.5403010487**;
organizer-repaired `s_boehler` is seventeenth at **+0.1792141337**.
The observed aggregate deficit is **0.7195151824**. The existing complete
[paired review](../review-20261006/round3-review.md) finds own final losses worse
on every common case versus rank one; all one-case-omission deficits stay positive.
Round 2 own rank was 10/60 at +0.1785757999, on different topology seeds.
The rank change does not isolate a causal method regression.

Rank one's observed score is a research target. It is neither a physical lower
bound nor a guarantee that our present search space contains that score.
A local candidate mean on different A100 cases cannot be subtracted from this
official H100 target as a matched improvement estimate.

The winner reports about 71.6 times fewer value evaluations than our entry.
That observation weakens throughput-only explanations. It does not reveal the
winner's initialization, solver, surrogate, gradient work or cost per call.
Competitor source and full state trajectories are absent from the release.
The [release README](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/1dc4d6e7d0ff656555f48bcf3c22a4d284779386/competition_data/round3/README.md)
labels intermediate checkpoints as conservative upper bounds unless exact.
Such checkpoints do not identify exact gain timing or counterfactual restarts.

## Evidence and authority are separate

The handoff receipt index contains 114 exact attempts: 95 originals and 19
recovery/infrastructure attempts. Original states at the saved cutoff are
77 completed, 14 failed workers and four running long workers. Recovery entries
include 16 completed attempts, two cancelled managers and one rejected submission.
These counts include infrastructure; they are not 114 scientific endpoints.

Full four-hour science consists of 74 successful originals and 14 registered
replacements. Long results require separate source, seed, curve and horizon
validation. The human subsequently transferred original monitoring to this chat;
the [transfer record](../../../.journal/day-review-20261010/MONITOR-TRANSFER.md)
retains exact scope. This review does not change those jobs or create a second
monitor or evening automation.

New science submissions require the human's campaign authorization plus the
current preflight in [ML Cloud operations](../../operations/mlcloud.md).
Scientific preference, permission to run, and permission to replace submission
449 are three separate decisions.
