# Publication kit: one story, one set of numbers, one look

Every outward output reads its numbers from `numbers.yaml` and its figure style from `pubstyle.py`.
A number that is not in the registry does not go into an output; add it here first, with its source.

## Outputs and how they relate

| Output | Repo / path | Contribution (one line) | Embargo | Target |
|---|---|---|---|---|
| ICLR 2027 blog post (owner writes the prose) | `~/Documents/GitHub/l2d-paper/blog-iclr27` (private GitHub) | Literature review: why LLM research agents narrow their exploration and which structural fixes the recent literature supports | No challenge specifics; anonymous; no self-promotion of our papers | Dec 7, 23:59 AoE (track page) |
| difo preprint | `~/Documents/GitHub/differometor-fast/docs/preprint`, public tree `difo-public` | An exact, fast, differentiable frequency-domain interferometer simulator | Public setups only (aLIGO, Voyager, cavity chain, fresh-seed UIFO grids) | arXiv ~Dec 4–5, then CPC; going public needs the owner's go |
| Challenge technical report, arXiv version | `technical_report/arxiv/` | Record of the Learn2Design entry: transfer-started search, why it works (resonance locks), the post-deadline coarse-first method, the leader gap | Waits for the SPRIND embargo; prepared now, released within hours of the lift | ready ~Dec 5 |
| Poster (final, printed) and talk | `docs/talk-20261211/` | The same story as the technical report, condensed | Shown Dec 11 | Dec 11 |
| ICML 2027 paper | `l2d-paper` | The general method: deep optima fast on unseen instances, across design families | — | ~Jan 22 |
| Agent/toolkit study (HX6) | `lab/` | Whether a persistent agent with the toolkit improves across rounds; context growth and compaction | — | later |

## The shared story (technical report, poster, talk)

1. Task: tune ~200 continuous settings of an unseen interferometer topology in 4 h; loss 0 = Voyager.
2. Key idea: start from solved designs; copying lands inside narrow resonance locks (81% of tunings within 0.01° of k·180°).
3. Why it works: a tuning's effect on the carrier does not depend on arm length, so donors keep their locks; snapping generic starts onto resonance closes 68% (CI 60–76%) of the gap.
4. Result: rank 13 of 110 (−0.418); the leaders are deep within 15 min (first place by 2 h); the gap is set early.
5. After the deadline: a faster solver closes a quarter of the gap (speed is not the main lever); an agent-written coarse-first method is 0.12 deeper at 30 min on the same solver (all ten), 0.22 on held-out topologies.
6. Mechanism of deep designs: two or more 4 km arms in series near 3.5 MW; light mirrors squeeze by radiation pressure.

The technical report describes and documents; the general claim (cross-family generalisation, start quality) is the ICML paper's.

## Rules

- Same term for the same thing everywhere: transfer (not transplant), chains (not lineages), submitted method, held-out topologies, coarse grid = 10 of 50 frequencies.
- Effects with paired 95% bootstrap CIs and wins out of n; prose, not number lists; author voice "we".
- Topology set named whenever a number differs between sets (e.g. faster solver: Round 4 22× −0.418→−0.549; Round-3 evaluation set 13× −0.419→−0.581).
- `check_numbers.py` lists numbers in an output's source that are not in the registry.
