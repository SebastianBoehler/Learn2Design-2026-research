# Publication kit: one story, one set of numbers, one look

Use `numbers.yaml` to check numbers and `pubstyle.py` for shared figure styling. Register new numbers with
their source. Some outputs embed their values in source or in a frozen export, so check the output itself.

## Outputs and how they relate

Dates in the table are planning dates unless a recorded event is named. The owner confirmed the SPRIND
embargo lift on December 11. The [December preprint plan](preprint-202612/plan.md) holds the current
research and manuscript gates.

| Output | Repo / path | Contribution (one line) | Scope or state | Planned date |
|---|---|---|---|---|
| ICLR 2027 blog post (owner writes the prose) | `~/Documents/GitHub/l2d-paper/blog-iclr27` (private GitHub) | Literature review: why LLM research agents narrow their exploration and which structural fixes the recent literature supports | No challenge specifics; anonymous; no self-promotion of our papers | Dec 7, 23:59 AoE (track page) |
| difo preprint | [difo](https://github.com/SebastianBoehler/difo) | Fast differentiable frequency-domain interferometer simulation | Code is public. Benchmark scope is public setups (aLIGO, Voyager, cavity chain, fresh-seed UIFO grids) | Earlier arXiv target ~Dec 4–5, then CPC |
| Challenge technical report, arXiv draft | `technical_report/arxiv/` | Record of the entry, transfer starts, post-deadline coarse-first experiments and the leader gap | Working draft; follow the December preprint plan | Earlier target ~Dec 5 |
| Poster (final, printed) and talk | `docs/talk-20261211/` | The same story as the technical report, condensed | Shown Dec 11 | Dec 11 |
| ICML 2027 paper | `l2d-paper` | Proposed study of start quality across design families on unseen instances | Research question | ~Jan 22 |
| Agent/toolkit study (HX6) | `lab/` | Whether a persistent agent with the toolkit improves across rounds; context growth and compaction | — | later |

## The shared story (technical report, poster, talk)

1. Task: tune ~200 continuous settings of an unseen interferometer topology in 4 h; loss 0 = Voyager.
2. Transfer carries tuned coordinates from solved designs. In 20 selected donors, 81% of tunings fall within 0.01° of a multiple of 180°. Mirror phase repeats at 180° and ordinary beamsplitter reflected phase depends on incidence angle.
3. In PF1, snapping the tested generic starts to resonance closes 68% (95% CI 60–76%) of their gap to transferred starts in best merit after 1,500 Adam steps on 20 topologies. The new topology can change the operating point and feasibility.
4. Submission 629 ranked 13 of 110 (−0.418). On the ten official Round 4 topologies, second and third place had checkpoint means near −0.87 and −0.86 at 15 min. First place's displayed mean was −0.042 at 15 min, −0.920 at two hours and −0.935 at four hours. The intermediate values are upper bounds.
5. At four hours the faster solver gives submitted S2fT about 24× the logged evaluations in the Round 4 rerun and closes about a quarter of the 0.516 gap to first. On Leonardo A100s with the fast solver, the coarse-first method and its larger library reach 0.119 deeper at 30 min on Round 4 (95% CI 0.081–0.157, 10/10) and 0.224 deeper on fresh set 3 (95% CI 0.100–0.385, 9/10). The methods use different clock origins on fresh set 3. The four-hour coarse-first interval includes zero.
6. In the deep designs we dissected, two or more 4 km arms run in series near 3.5 MW. The light-mass ablation implicates radiation-pressure dynamics. It cannot separate ponderomotive squeezing from optical-spring gain.

## Rules

- Use consistent names for transfer, chains, submission and topology panels. The coarse method uses its own
  10-point grid over the same frequency band. The full scoring grid uses 50 points.
- Effects with paired 95% bootstrap CIs and wins out of n; prose, not number lists; author voice "we".
- Topology set named whenever a number differs between sets (e.g. faster solver: Round 4 ≈24× logged evaluations, −0.418→−0.549; Round 3 ≈13×, −0.419→−0.581).
- `check_numbers.py` lists decimal strings in an output's source that do not appear in the registry. Check meaning against the receipts.
