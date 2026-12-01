# AN1: where search goes, and what separates deep designs (December 1, 2026)

This note covers exploratory analyses of designs we have already recorded. No cluster runs were made. Code is in
`lab/analysis/an1_*.py` (tests in `lab/tests/test_an1.py`). Data and figures are in
`.journal/day-review-20261011/fused2/data/an1-20261201/`. Intervals are 95 % (bootstrap over topologies, or Wilson
for proportions). Everything below observes method-mixed runs. Most results rest on ten cases with one run per arm,
so read them as patterns to test, not as established effects.

## Data

- **Recorded 4 h runs.** We used the ten official Round 4 cases with their official seeds from four batches: BASE on
  Leonardo (b038), BASE on Ferranti (b053), b10x (b039) and split (b052).
  - From each run's reservoir: the best-so-far design at 5, 10, 15, 30, 45, 60, 90, 120, 180 and 240 min. BASE
    logs its first full-fidelity design only at about 49 min.
  - From each run's first chain snapshot: the four rows kept at the commit (0.40 of the budget).
  - Each run's endpoint.
- **Context.** All 201 atlas endpoints on the same topologies, from any campaign, including ST1 polish.
- **Valleys.** The `lab basins` share criterion: overlap of hard-side carrier-power shares ≥ 0.5. We grouped greedily
  from the deepest design, over all designs of a topology.
  - Power shares come from a jitted copy of `prune.power_report` (`an1_share.py`). It agrees with the reference to
    relative error 0 on every topology checked and takes 0.04 s per design instead of about 50 s on a loaded CPU.
  - The ST1 diagnostic is slow only because its simulation runs uncompiled.
- **Frequency, shape and structure analyses.** These use the atlas snapshot of November 29: 678 distinct feasible
  endpoints on 54 topologies with five or more designs. Each design's 50-frequency curve
  lf_k = log10(ours / Voyager) averages exactly to its loss.

## 1. Maps of the search (figures `fig-map-r4-c10`, `fig-map-r4-c1`, `fig-timeline`)

**Which map to use.** We compared three representations:

- unit coordinates;
- physics coordinates (reflectivity as logit; tunings and angles as cos/sin of 2θ, so 0°, 180° and −360° coincide;
  log masses and lengths);
- power shares, mapped by classical MDS on 1 − overlap.

All three place designs near designs of similar depth to a similar degree. The rank correlation between a design's
loss and the mean loss of its three nearest endpoints averages 0.55 (physics), 0.56 (unit) and 0.45 (shares) over
the ten cases, with large spread between cases (one case near 0 in two of the three).

We use the power-share map in the talk because it is the valley definition: it shows the valleys as separate islands
and the moves between them as jumps. The 2-D PCA of parameters is misleading. It draws the four recorded runs of a
case as one tight cluster, but in the full space their endpoints are as far from each other (median 0.49) as from
the other atlas endpoints (0.50).

**The valley a run ends in is mostly chance at n = 1.**

- BASE run twice with the same seed (Leonardo and Ferranti) ends in the same valley on only 3 of 10 cases.
- split or b10x ends in the same valley as a BASE run in 14 of 40 pairs, and split with b10x in 3 of 10.
- So strategies differ from BASE about as much as BASE differs from its own rerun. A per-case valley comparison
  between two single runs therefore says little about a strategy.

**Runs find the deepest known valley and then leave it.**

- 26 of the 40 runs had their best-so-far design in the case's deepest known valley at some checkpoint before the
  end. Nine of them left it, and only 3 runs arrived there at the very end.
- Ending in the deepest valley: BASE 9/20 [0.26, 0.66], split 7/10 [0.40, 0.89], b10x 4/10 [0.17, 0.69]. That
  suggests split may lean toward the deepest valley, but the intervals overlap.
- At the commit, the four kept rows already contain the final valley in 38 of 40 runs and the deepest valley in 30
  of 40. This agrees with `commit_valleys`: the commit holds the right valley, and the lead row or later drift loses
  it.
- For the fast-start arms (split, b10x), the 5-minute best design is already in its final valley in 40–50 % of runs
  and in the deepest valley in 50 %.
- On c1 and c10 (maps), the runs pass through a shared intermediate valley around 60–90 min and then fan out to
  different final valleys.

## 2. Frequency patterns (`fig-spectrum`, left)

Within each topology, we asked which frequencies move most when a design is deeper. Normalised so that an even spread
is 1, the slope of lf_k on total loss carries these shares of the depth difference:

| band | share of depth difference | share of the 50 frequencies |
|---|---|---|
| 20–108 Hz | 0.29 [0.24, 0.34] | 0.32 |
| 121–736 Hz | 0.42 [0.39, 0.46] | 0.34 |
| 824–5000 Hz | 0.29 [0.23, 0.33] | 0.34 |

Deeper designs gain most in the middle band, peaking near 200–400 Hz.

Comparing the best design of a topology's deepest power-route valley with the best of its second valley (54
topologies) gives a different shape: 0.42 [0.31, 0.56] low, 0.37 [0.28, 0.48] mid and 0.21 [0.06, 0.33] high. The
second valley loses least at high frequencies, and the low band leans upward. That lean is not established, because
its interval reaches the even 0.32.

The test of whether between-valley differences have a different spectral shape from within-valley polish was
possible on only 8 topologies (route basins are finely split) and is inconclusive: every band difference includes 0.
This repeats the earlier caution that a low-band valley signature is not supported, and this test does not establish
one.

The leaders publish only totals. seament is 0.18 lower than our best-known design on average over the ten R4 cases
(0.06–0.26), but we cannot say in which band that gap sits.

## 3. A learnable signal: spectral shape transfers across topologies (`fig-spectrum`, right)

Remove each design's mean (its total depth) from its 50-frequency curve. The remaining shape still predicts how far
the design is from its topology's best. The test uses only the five nearest shapes from other topologies:

| design set | rank correlation | shuffled-depth null (95 %) |
|---|---|---|
| all endpoints | 0.70 | [0.18, 0.30] |
| within 0.3 of the best | 0.47 | [−0.11, 0.13] |
| 4 h runs only, 20 topologies | 0.62 | [−0.17, 0.15] |
| 4 h runs only, within 0.3 of the best | 0.41 | [−0.24, 0.14] |
| neighbours from other campaigns too | 0.53 | [−0.16, 0.06] |
| neighbours from other campaigns, within 0.3 of the best | 0.41 | [−0.12, 0.12] |

The null shuffles depths within each topology. "Neighbours from other campaigns" excludes the same topology and the
same campaign, which removes the "same method, same shape" confound.

So depth leaves a spectral fingerprint that is shared across topologies. This is the kind of pattern a learned
surrogate or generative prior (the "foundation model for global search" idea) could use. The open question is
whether it is visible early enough in a run to steer the search; endpoints alone cannot answer that.

## 4. Structure → depth (`struct.json`)

Across 54 topologies, more directional beamsplitters (circulators) go with deeper results: best ρ −0.51
[−0.65, −0.22], median ρ −0.52. Plain beamsplitters and parameter count go the other way (ρ +0.42 and +0.46).
Squeezer, homodyne and laser counts show no clear relation.

On the ten R4 cases, our best-known design tracks circulator count closely (ρ −0.92) and seament's does not (ρ
0.01), which repeats PB1's check 0 with the larger atlas. Our gap to seament is largest on circulator-poor cases
(0.25–0.26 at 2–3 circulators against 0.06–0.15 at 6–7).

The donor question (which library donor leads to which valley) cannot be answered from what we record. Neither
result.json nor the recorder logs which library entry seeded a lineage, so attribution would need a run-side change.

## 5. Bounds and locks (`bounds.json`)

Within topologies, deeper endpoints have more heavy masses at 200 kg (ρ −0.33 [−0.44, −0.22]; 0.46 of masses in the
deepest quartile against 0.38 in the rest). They also have more 4 km lengths (−0.26), more lasers switched off
(−0.24) and more tunings locked to multiples of 180° (−0.23; 0.74 against 0.66). Light masses at the bound go
slightly the other way (+0.17). Squeezer settings and reflectivities at bounds show no relation, consistent with the
October finding that injected squeezing does not matter.

## Talk figures

1. **`fig-timeline`**: when the final valley is chosen, and that runs leave the deepest valley they already found.
2. **`fig-map-r4-c10`**: the power-share map, left panel only. Four runs with the same seed fan out into different
   valleys. Label it in plain words: "each island is a power route; lines are a run's best design over four hours".
3. **`fig-spectrum`**: where deeper designs gain, and the cross-topology transfer of spectral shape. This one goes in
   if the talk covers learned priors.

## Limitations

- Ten cases and one run per arm; the valley-hit differences between arms are not resolved.
- Valley labels depend on the greedy share grouping and on which designs exist; "deepest known valley" includes ST1
  polish of our own endpoints.
- No hand-over rows and no low-fidelity designs are recorded, and BASE has no design before about 49 min.
- The frequency and shape results use the November 29 atlas snapshot (lab batches after b015 are not in it; a
  rebuild was in progress).
- Leaders' per-frequency curves are unknown.
