# Learn2Design: updated research overview

**Evidence cutoff: October 13, 2026, 22:18 Europe/Berlin.** Eight-page update of the October 8 overview. Figures use frozen local exports. Differences are candidate minus control; negative values improve loss.

## Where we stand

**Library-majority admission made the large improvement. L is the current default candidate under its recorded rule.** L expands C2's endpoint library from 203 to 335 designs. Its 46 matched four-hour pairs give **−0.017 ± 0.017 SE** versus C2, with 25/46 wins. This is a modest, uncertain improvement. The remaining L P2 pairs and later panels are incomplete in this snapshot. [S1–S3]

| Package | R3 case mean | Evidence | Current state |
|---|---:|---|---|
| C | −0.274 | Local, 10 cases × 2 seeds | Uploaded as submission 509 on October 12 |
| C2 | −0.309 | Local, 10 cases × 2 seeds | Comparator for recent candidates |
| L | — | 46 matched pairs versus C2 | Default under recorded non-inferiority rule; H100 smoke passed |
| Rank 1 / rank 2 | −0.540 / −0.444 | Official H100 | Published Round 3 reference |

**C2's local score would sit third against the published Round 3 board.** That comparison uses exposed cases, local A100 development runs and two optimizer seeds. It does not predict final hidden-topology rank. No new official C score is available in the retained manifest. [S3–S4]

## What changed today

- **L:** small favorable paired effect; its exact package passed a 75-minute H100 run.
- **R:** the complete 24-pair ramp-in panel improves by −0.017, but misses its promotion threshold. Combined candidate LR remains unresolved.
- **J:** the completed 24-pair panel worsens loss by +0.060. H's early advantage also erodes by four hours.
- **fork5:** faster stepping has no growing depth advantage on nine retained continuations. K-share was dropped in the campaign log.
- **Latest S screen:** 12 completed one-hour pairs give +0.004 versus C2 at the same time. P and LC16 have no retained endpoint result here.

**Final deadline:** October 15, 23:59:59 AoE = October 16, 13:59:59 Berlin. October 14 midday is now a checkpoint upload, not the final freeze. The official final uses ten private topologies and a four-hour budget. [S1, S8]

<!-- page -->

## 1. The competitive gap opens early

![Updated Round 3 anytime comparison](../../run_data/overview-20261013-evening/01-anytime.png)

**C2 mean −0.309; rank 1 mean −0.540: a gap of 0.231 at four hours.** C2 spends roughly its first 15–20 minutes admitting starting designs. Rank 1 already reaches negative mean loss early. These curves support prioritizing access to good starting designs. They do not reveal rank 1's algorithm. [S2, S4]

![Updated per-case endpoint comparison](../../run_data/overview-20261013-evening/02-cases.png)

Each local bar averages two optimizer seeds within one topology. Official bars use the organizer's single evaluated seed. Differences vary strongly by case; a library that works on one topology can miss another. The final competition uses new private topologies.

Official intermediate checkpoints are retained best-feasible bounds; the final 240-minute scores are exact. Local curves use retained feasible best-so-far exports. Hardware and seed scope differ, so this comparison diagnoses the gap rather than proving hardware transfer. [S4]

<!-- page -->

## 2. What the new paired panels establish

![Candidate contrasts from current retained endpoints](../../run_data/overview-20261013-evening/03-contrasts.png)

Intervals show **mean ± 1.96 standard errors**, computed after averaging repeated seeds within topology. They are descriptive normal approximations. Different rows use different cohorts and cannot rank all packages on one common population. [S2]

| Comparison | Matched pairs | Mean ± SE | Interpretation |
|---|---:|---:|---|
| C2 − C | 50 / 33 topologies | −0.013 ± 0.024 | Statistically unresolved |
| H − C2 | 49 / 33 topologies | −0.011 ± 0.021 | Misses recorded promotion rule |
| J − C2, P1 | 24 / 24 topologies | +0.060 ± 0.022 | Harmful completed panel; 7/24 wins |
| R − C2, P1 | 24 / 24 topologies | −0.017 ± 0.024 | Small uncertain gain; 15/24 wins |
| L − C2, P1+P2 | 46 / 46 topologies | −0.017 ± 0.017 | Recorded rule currently passes; 25/46 wins |

**L P1:** 24/24 pairs, −0.020 ± 0.024 SE. **L P2:** 22/24 pairs, −0.013 ± 0.025 SE. No missing endpoint is imputed. P1 includes reused development contexts; P2 is the stronger prospective check. Library/source overlap means these panels are not all unseen-target evidence. [S1–S2, S6]

The campaign uses a normal prior with mean zero and SD 0.04. L's pooled posterior mean is −0.014, P(improvement) 0.819. R's posterior mean is −0.013, P(improvement) 0.729; its required probability is 0.80. These are campaign decisions, not official competition rules.

H's **run-weighted** mean is about −0.003; its **equal-topology** mean above is −0.011. Those summaries weight repeated seeds differently. Neither establishes a clear four-hour advantage. The earlier C-vs-MAL5-new stage-1/stage-2 gains were approximately −0.157/−0.106 on 25 pairs each. [S1–S3]

<!-- page -->

## 3. Early leads and faster stepping do not guarantee depth

![L and H paired differences over the scored clock](../../run_data/overview-20261013-evening/04-time-effects.png)

L's first-hour advantage becomes smaller at four hours. H shows the sharper warning: reducing the step after reaching negative loss creates an early lead that largely disappears. The completed J panel confirms that a small-step cap can worsen the endpoint. Shading uses topology-level mean ± 1.96 SE. [S2]

![fork5 step-rate diagnostic](../../run_data/overview-20261013-evening/05-fork5.png)

**fork5 separates step rate from step size.** From identical saved states, it compares the recorded rate2 and rate1 continuations at the scheduled learning rate. Nine of twelve planned cases are retained. The average difference is around −0.02 and does not grow over 54 minutes. Only 1/9 cases reaches the recorded −0.03 threshold at the final diagnostic mark. [S1–S2]

The earlier fork4 advantage mixed faster focused stepping with a fivefold smaller step. It could not isolate rate. fork5 weakens rate as the main depth lever on these selected locked states. It does not reject every population allocation method or establish four-hour performance. K-share's smoke passed, but no four-hour K-share panel is retained.

<!-- page -->

## 4. Library coverage is the strongest remaining lead

![Reported donor-lineage and rotation results](../../run_data/overview-20261013-evening/06-coverage.png)

**At 60 minutes, library starts carried the best design in 136/136 complete four-hour histories in the latest data-mining review.** Native starts locked in 3/288 slots. This motivates improving donor coverage and admission. It does not prove that removing native slots improves the final score. [S6]

The review reconstructed admission in 144/144 retained histories. Among the 136 four-hour histories, 100 had reached negative feasible loss by 60 minutes. Of the 36 others, **31 had no donor observed to lock in any replicate**. Target-topology differences account for 84% of reported best-at-60 variance. These are retrospective associations, not randomized component effects.

| Predictor | Reported result | Meaning |
|---|---:|---|
| Best admitted merit | Spearman ρ +0.61 with best@60 | Better auditioned starts tend to end deeper |
| Maximum donor prior | Spearman ρ −0.45 | Past transfer success helps predict useful donors |
| Global Hamming distance | Lock AUC ≈0.51 | Whole-topology similarity barely distinguishes locking slots |
| Donor prior | Lock AUC 0.74 | Prior transfer evidence is more useful than global distance |

AUC measures how well a predictor separates locking from non-locking slots; 0.5 is chance. Donor priors were computed while leaving out the target topology. The reported uncertainty uses a topology-cluster bootstrap. [S6]

**Quarter-turn library entries lock at a similar observed rate to deep originals:** 136/486 admissions versus 47/166. This supports testing rotations as additional transfer candidates. It does not guarantee four independent opportunities per design.

The newest LC4/LC16 library has **800 designs across 237 topologies**, compared with L's 335/108. It combines rotated designs, inherited donor priors, and own-orbit exclusion. LC16 also uses 16 library slots. These packages are prepared for screens; no performance result is retained. [S1, S6]

<!-- page -->

## 5. Hardware checks and scientific limits

![Latest H100 batch benchmark](../../run_data/overview-20261013-evening/07-hardware.png)

**A single batch of 16 takes 1.063 seconds; two calls of eight take about 1.186 seconds.** The measured gain is only about 10%, not the earlier suggested doubling. Batch 16 fits on the tested H100 80 GB but ran out of memory on the A100 40 GB. The campaign dropped B16 rather than promote an untested code path. Timings here are transcribed from the frozen campaign log. [S1]

**L's exact bytes passed an end-to-end H100 run:** 4,500 scored seconds, best feasible loss −0.396, 59,760 evaluations. The native screen used chunk 32 on 80 GB. The package SHA-256 prefix was `1e274d8a`. This is runtime qualification on one case, not a four-hour endpoint comparison or an official score.

| Audit finding | Current evidence | Implication |
|---|---|---|
| Main-loop chunk probe picks 8 first | H100 batch timing measured | Large batch-rate breakthrough not supported |
| Admission re-heats step ≈0.02 → 0.187 | R panel complete | Ramp-in benefit remains uncertain |
| Selection clears Adam moments | Review reports a short stall | Diagnostic finding; no isolated endpoint gain |
| Host/scoring overhead | Review reports <0.1% host overhead and 0/268 score changes | These checks do not explain the main score gap |

**Physics interpretation remains conditional.** Local reviews describe deep designs as coupled multi-cavity interferometers with strong circulating power. Squeezing and several readout/continuation probes were null on selected designs. These observations do not establish a universal physical ceiling. [S1, S7]

Claude Science's optical-spring review supplies mechanism hypotheses and a matched seeding experiment. It also lists missing simulator details that affect interpretation. No proposed experiment was executed for this report. Physical discovery claims require checks beyond competition loss, including independent simulation and realistic stability/noise constraints. [S7]

<!-- page -->

## 6. Latest screens and unresolved candidates

![Newest one-hour S screen against time-matched C2 controls](../../run_data/overview-20261013-evening/08-init-screen.png)

**S has 12 completed pairs out of 49 planned contexts.** At 60 minutes, S − C2 is **+0.004 ± 0.052 SE**, with 5/12 wins. S uses shorter audition rungs. This partial panel has no clear advantage. The screen stops at one hour while preserving the four-hour schedule; its endpoint must be compared with C2 at one hour. [S1–S2]

| Candidate | Intended change | Status at snapshot |
|---|---|---|
| L | Expanded endpoint library | 46 matched four-hour pairs; default under its rule |
| LR | R ramp-in + L library | Stage 2 declared; no local completed endpoint panel |
| S | Shorter audition rungs | 12 completed one-hour pairs; partial |
| P | Donor-prior admission | Infrastructure receipt only; no endpoint result |
| W | Later learning-rate decay | Declared/staged in log; no endpoint result retained |
| LC16 | Rotated library, prior cap, 16 library starts | Built and screen launched in log; no endpoint result |

**LR replaces L only if its predeclared pooled ramp-in effect passes:** posterior ≤ −0.010, P(improvement) ≥ 0.80, LR − L on P2 ≤ +0.03, and no failures. The pooled contrast combines R − C2 on P1 with LR − L on P2. It is not a direct ranking of every package. [S1]

LC16's screen gate targets a −0.03 first-hour improvement with probability ≥0.80, or a lock-by-35 advantage of at least 4/24. Passing that screen would justify a four-hour confirmation, not a submission-performance claim.

The log records cancellation of exactly 22 panel-3 workers to prioritize initialization screens. That makes previous overnight completion estimates stale. This report does not query the scheduler, inspect pods, launch compute, or alter a submission.

<!-- page -->

## 7. Submission plan and evidence trail

**Uploaded artifact:** C, Codabench submission **509**. ZIP SHA-256: `67f27c9def9f0e247ef051d476f829b944f4247f3ecf713d21e07ac1f54381a7`. The manifest's last portal observation was October 12 at 14:19 Berlin: **Submitting**. Its no-official-score status is retained. [S3]

The October 13 human report says uploads currently receive an approximately 30-minute validity run without score feedback. That report was not independently checked in the portal. Official scoring still uses the best feasible result within four hours on each of ten hidden topologies; the final uses its own private topologies. Only the last submission before the deadline counts. [S1, S8]

| Scheduled Berlin time | Campaign plan recorded at 21:00 |
|---|---|
| October 14, midday | Checkpoint upload of best tested package; iteration continues |
| October 16, about 09:00 | Final package freeze |
| After final freeze | H100 validation of exact final bytes, subject to available budget |
| October 16, about 11:00 | Human final upload target |
| October 16, 13:59:59 | Official deadline, converted from October 15 AoE |

These are scheduled targets, not completed actions. Candidate choice depends on retained gate data and exact executed package identity. The latest recorded plan supersedes the morning's final-freeze schedule. [S1]

## Sources and reproduction

| Source | Frozen receipt or authority |
|---|---|
| S1 | `.journal/day-review-20261011/fable-log.md`, entries through 21:45 October 13 |
| S2 | `tools/*.jsonl` local result/curve exports; frozen copies in `run_data/overview-20261013-evening/inputs/` |
| S3 | `submissions/current/manifest.json`; frozen submitted artifact identity |
| S4 | `run_data/official_round3/1dc4d6e7d0ff/round3/`: seeds, leaderboard, runs, checkpoint summary |
| S6 | `debate3/datamine.md` and `debate3/sota.md`; reported retrospective analyses, dated October 13 ≈22:00 |
| S7 | `external/claude-science-optical-spring-review.md`; preserved external hypothesis review |
| S8 | Official [timeline](https://github.com/artificial-scientist-lab/Learn2Design-2026#timeline) and [scoring](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/scoring.md), rechecked October 13 |

All paths refer to this checkout; S2/S6/S7 abbreviate the day-review journal root. Input hashes and recomputed statistics accompany the plots. Endpoints, pairing keys and curve consistency are checked locally. This report does not independently replay every simulator history or verify full source provenance for every exported arm. Retrospective mining, hardware timings and physics interpretations remain attributed to their receipts.
