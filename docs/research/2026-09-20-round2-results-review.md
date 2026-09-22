# Round 2 result, expectation audit, and public references

Observed September 20, 2026. Official source is pinned to
`53c672eca12dc36ef8e3ada91fed802ab4325bab` in
[Learn2Design-2026](https://github.com/artificial-scientist-lab/Learn2Design-2026/tree/53c672eca12dc36ef8e3ada91fed802ab4325bab/competition_data/round2).
No cloud action, submission change, or external message was performed.

## Imported evidence

Local snapshot: `run_data/official_round2/53c672eca12d/`.
All 367 Round 2 files, the leaderboard image, Round 1 files and supporting
README/submission/license documents are retained: 637 files, 10,324,769 bytes.
Every file matches the pinned Git blob identity; `download-manifest.json` also
records SHA-256. Both official manifests validate (366 Round 2 files plus its
manifest; 264 Round 1 files plus its manifest). Recomputed every participant mean.
Round 2 includes 60 participants, 600 runs and 3,600 checkpoints, all 60 individual
reports/plots, and the ten shared seed pairs. These are all published release
files, not private submitted ZIPs, repaired organizer source, or full trajectories.

`run_data/official_round2/analysis/analyze.py` reproduces the assessment, checks
all Round 2 manifest hashes and all 600 exact endpoint/checkpoint correspondences,
and writes `assessment.json` plus `paired-gaps.csv`. All checks passed.

## Official outcome

| Rank | Participant | Mean feasible loss |
|---:|---|---:|
| 1 | actuwien | -0.2107613631 |
| 2 | danilolapegna | -0.1139796034 |
| 3 | mhtaylor | -0.0171968065 |
| 4 | lodev | 0.0370556270 |
| 5 | ibarapascal | 0.0883096554 |
| 10 | s_boehler | 0.1785757999 |

Our score and rank match the organizer email supplied by the user. No failed or
random-search-fallback runs; mean feasibility 85.247%, mean evaluation count
138,310.4, mean time to best 231.90 minutes. Round 1 was 31/43 at 0.8858373735.
Ranks improved, but the two rounds use different topologies and participant
fields: subtracting their scores does not isolate algorithm improvement.

## Was top five an evidence-backed expectation?

No. It was an ambition, not a calibrated forecast. Before submission, EXP109
provided two development wins over the native public reference, mean delta
-0.0308801; one win was only -0.0077701. EXP112 confirmed two fresh wins over our
old submission, not another strong-reference panel. Its candidate mean -0.030679
came from different topologies and was not a prediction for the official mean.
H100 transfer remained unverified. See the EXP109/112 closure reports and
`docs/research/round2_assessment_2026-09-06.md`.

An earlier public implementation's Round 1 rank does not transfer to our derivative
on the next hidden panel. The actual fifth-place gap is +0.0902661, nearly three
times the small-panel EXP109 effect, but those effects are on different panels and
cannot be algebraically combined. Tenth place is disappointing relative to the
ambition; it is not a contradiction of a validated top-five prediction.
The process weakness is broad-generalization evidence and expectation calibration,
not evidence that more compute automatically should have bought five positions.

## Where the gap comes from

We lose 7/10 paired runs to fifth place, with mean gap +0.0902661. Two deficits:

| Official run | Ours | Fifth place | Our deficit |
|---:|---:|---:|---:|
| 8 | 0.2219793 | -0.3665683 | +0.5885476 |
| 10 | 0.2134319 | -0.0483934 | +0.2618253 |

These account for 94.207% of the net summed gap, after offsetting wins elsewhere.
This is a retrospective decomposition, not evidence we can repair just two cases
and generalize. The winner beats us on 9/10, with mean gap +0.3893372: that is a
broader deficit, not one catastrophic failed run.

| Minutes | Ours | Fifth place | Winner |
|---:|---:|---:|---:|
| 15 | 0.459014 | 0.459484 | 0.359876 |
| 60 | 0.364854 | 0.320352 | 0.080187 |
| 120 | 0.274886 | 0.209187 | -0.023559 |
| 180 | 0.231664 | 0.137132 | -0.160978 |
| 240 | 0.178576 | 0.088310 | -0.210761 |

Intermediate values are sampled upper bounds unless individually marked exact;
only the final column in time is uniformly exact. Nearly equal early means hide
per-case differences. On run 8, fifth place starts worse at 15 minutes but reaches
-0.3300 by 180 minutes; ours is still +0.3014. On run 10, fifth place already leads
at 15 minutes. Thus both initial quality and subsequent search deserve diagnosis.
Our final-hour gain is 0.053088; we are not globally flat or finished early.
Evaluation counts alone do not establish a hardware or algorithmic cause.

## Compatibility issue

The user's organizer email reports replacing internal parameter metadata with
public API access, removing an unused second-problem fallback, and fixing the
entry interface, without changing the normal optimization path. This is a real
packaging/contract gap to close before Round 3, not a demonstrated explanation
for the ranking. The repaired source is not part of the public release, so exact
byte-level reconstruction is unavailable here. Preserve submission 213's original
bytes. The new upstream submission guide documents `tools/validate_submission.py`;
static validation and an official-interface smoke should precede a future package.
Do not assume a static validator alone establishes numerical equivalence.

## Public code refresh

GitHub returned eight direct forks. Their default-branch trees were inspected,
along with repository search and targeted web searches. Full inventories and
seven inspected source files are in `run_data/official_round2/reference-audit/`.
Source files match their pinned Git blob hashes. No downloaded code was executed.

- [Imbernoulli](https://github.com/Imbernoulli/Learn2Design-2026/tree/8a9fa0f41bc922d88beeb007c6ac232a26eb4651):
  unchanged from our September 5 audit; no new public recipe.
- [YesterdaysLemon](https://github.com/YesterdaysLemon/learn2design/tree/f117bed969a483699c1cb21c8d5a1a8fe3bd3989):
  same default-branch revision as September 5; no new promoted implementation.
- [ReanFernandes](https://github.com/ReanFernandes/Learn2Design-2026/tree/484af232e02bb4214d44251eb82ff652d855deea/experimentation):
  batched Adam with independent plateau-triggered restarts, alternating noisy
  personal best and fresh random starts. Source explicitly says CPU correctness
  only, not calibrated H100/UIFO performance. Useful restart-policy reference,
  not a demonstrated stronger baseline. Its LR/betas came from short Voyager tests.
- [jacobdenobel](https://github.com/jacobdenobel/Learn2Design-2026/blob/ad6563e6b165f50cb94ba342f904f08cc6a165e3/learn2design/example_algorithms/component.py):
  component-family MLPs modulate Adam step scale and residual using parameters,
  gradient/moments and public topology context. Zero heads start as Adam; optional
  pretrained weights or online adaptation activate learning. The example supplies
  neither weights nor online learning. No trained weights or full UIFO performance
  evidence found in this tree. Interesting architecture, not a proven competitor.
- tuomorphism, Sar2580P, kevinknights29, secdev02 and CamArmstr default trees did
  not expose an additional submission implementation; standalone
  probablymomjeans/learn2design- contained no usable optimizer source.

No exact Round 2 top-five submission source was identified. This is a bounded
public/default-branch search, not proof no code exists elsewhere. Do not identify
a GitHub owner with a leaderboard participant without supporting evidence.

## Next decision, before more compute

Cross-round turnover is substantial but mixes entrant and method changes. Exact
participant-ID matching finds20returning names and40Round2-only names; only
jagarwal and giannischalk remain from the previous top10 (1→8 and2→7).
Returning improvements include lodev25→4, gabrielekarra37→6 and s_boehler31→10.
Round2's first three names have no Round1row. Therefore this is not a controlled
re-ranking of identical optimizers. Changed submissions, test topologies and
entrants prevent attributing movement to optimizer variance or method gains alone.
Among the20returning names, within-cohort Spearman rank correlation is0.300752,
so relative order also changed beyond entrant turnover (descriptive only).
Both pinned leaderboard CSVs under competition_data reproduce these counts.

1. Close the public-interface packaging gap in a future artifact and establish
   reproducibility against the preserved submitted method; do not alter 213.
2. Use released runs 8/10 (and a good case such as 2) as retrospective diagnostics.
   First compare unchanged submitted method and native reference, with repeats
   and a matched runtime, to separate stochastic spread from systematic weakness.
   Preserve nominal four-hour schedules; short prefixes cannot rank late gains.
3. If deficits reproduce, separate initialization from later search with common
   starting states and per-chain progress. Test one stagnation/recycling policy
   only if the telemetry shows wasted chains; do not launch another cosmetic
   initial-noise variant merely because it is easy. Component-wise learned updates
   need an independent training/validation case before allocating a campaign.
4. Confirm any selected change on a broader untouched full-budget panel, with
   repeats for small effects and an explicit hardware-transfer check. Released
   Round 2 seeds are now public diagnostics, never fresh confirmation.

This is a research recommendation, not a new campaign launch. Existing EXP124
source and gates remain unchanged; its gate outcome must be recorded independently.
