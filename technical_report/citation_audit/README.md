# Citation audit of the technical report (October 28, 2026)

Scope: every `\cite` in `technical_report/submission-20261104/report.tex` (the emailed report, in git history at `3869c68e9`; 26 references, one claim sentence each).
Method:

1. **Metadata.** Each entry was checked against Crossref (DOI), the arXiv API (eprint) or a live URL: title, authors,
   year, venue. Result in `metadata.json`.
2. **Full text.** 18 papers were downloaded as PDFs (arXiv versions, JMLR, the CUPED author PDF). Software and dataset
   entries use their README and docs at the cited version, plus the Imbernoulli submission code at commit 8a9fa0f4.
   The source texts are not committed (copyright); `retrieve.py` expects them in `src/<key>.txt`.
3. **Retrieval.** Sources were cut into 160-word chunks with a 40-word overlap and indexed per source with
   bge-small-en-v1.5 embeddings plus BM25 (hybrid score). For each citation the queries are its claim sentence and
   the specific sub-claims it must support (`queries.json`). The top passages were read and judged by hand.
   `evidence_top1.json` keeps the best passage per query.

## Verdicts

| Key | What the report uses it for | Verdict |
|---|---|---|
| learn2design2026challenge | task, loss, budget, feasibility | supported (README: loss as mean log10 ratio to Voyager; `is_feasible` = every power at or below its threshold) |
| differometor2025 | the simulator | supported |
| dfbench2025 | the benchmark objective | supported (Voyager reference loss, power thresholds) |
| imbernoulli2026parallel | public parallel-Adam entry: transplants dataset designs, screens starts, multi-start Adam | supported (docstring: multi-start Adam with Differometor-30k transplant warm starts; `_screen_once` screening pass); MIT confirmed via GitHub API |
| kingma2015adam | Adam | supported |
| jamieson2016successive, li2018hyperband | successive halving | supported (Hyperband calls successive halving as a subroutine) |
| jaderberg2017pbt | "exploit-then-explore ... akin to" PBT | supported as an analogy (PBT's exploit and explore steps) |
| deng2013cuped | variance reduction in paired tests | supported; CUPED was actually used (docs/research/2026-10-15-handoff.md) |
| cawley2010overfitting | guards against selection bias | supported (optimistic bias from over-fitting in model selection) |
| miao2017fundamental | passive coherent-light bound for the stored energy | supported: the bound is set by the power fluctuation of the stored field, and the paper names internal ponderomotive squeezing as the way to raise it |
| buonanno2002optical, miao2015unstable (Oct 29; replaced kimble2001conversion, buonanno2001quantum) | radiation-pressure gain / optical springs | supported: Buonanno & Chen 2002 is the canonical optical-spring paper (Crossref checked); Miao 2015 beats the Mizuno limit with an active optomechanical filter. Kimble 2001 (QND readout, filter cavities) fit poorly because the deep designs drop squeezing |
| mizuno1995thesis (added Oct 29) | the passive sensitivity–bandwidth bound our `bound.py` implements | supported: Miao 2017 cites it as "the Mizuno theorem" [4], J. Mizuno, PhD thesis, University of Hannover (1995); title confirmed as MPQ report 203 |
| adhikari2020cryogenic, levin1998internal, pygwinc | Voyager classical noise | supported; our noise code scales pygwinc 0.6.2's Voyager budget and uses Levin's 1/w scaling (`lab/realistic_noise/budget.py`) |
| finesse3, brown2020pykat | Finesse 3 cross-check | supported (Finesse 3.0.2 used, docs/research/2026-10-20-finesse-crosscheck.md) |
| klimesch2026gravitune | GraviTune designs | supported, **wording fixed**: the dataset calls them "simplified", not "pruned" |
| armezzani2026esqueranto | esQueranto quantum-light testbed | supported |
| schubert2024invrsgym | photonic demultiplexer testbed | supported (invrs-gym includes a wavelength-demultiplexer challenge) |
| ruizgonzalez2023pytheus | graph-based quantum-optics design | supported |
| liu2026agentnative | "in the spirit of" agent-native artifacts | supported |
| shi2026oeb | agents' research traits follow the model more than the task | supported: "for every trait, the model that ran explains more of its variance across runs than the task (a median of 43% against 7%)" |

| karpathy2026autoresearch (added Oct 28) | our first month's agent loop "edited the code, scored it and kept what improved" | supported (README: the agent modifies the code, trains for a fixed time, keeps or discards by one metric); our notes already called it the autoresearch loop (docs/research/round2.md) |
| siegel2024corebench, starace2025paperbench (added Oct 28) | artifacts "reproducible by people and agents" | supported as context: both benchmark agents reproducing published research; metadata checked on arXiv |
| jiang2025aide (added Oct 28) | Weco's agent loop used in early August | supported: AIDE is Weco's published method (arXiv 2502.13138, metadata checked); our `.weco/` records hold the August proxy runs, and the retrospectives note their gains often reversed at four hours |

No reference was fabricated, and no claim misstates its source. Not cited: openai/parameter-golf. It is a related
open-leaderboard challenge but left no trace in our work, so citing it as an influence would be inaccurate.

## Changes made

- **Official citations.** `learn2design2026challenge` and `differometor2025` now use the author lists and titles that
  their READMEs ask for. Before, both were credited to "Artificial Scientist Lab".
- **Versions as used:** Differometor 0.0.5 (2026), dfbench 0.3.3, Finesse 3.0.2, pygwinc 0.6.2.
- **Venues:** Hyperband → JMLR 18(185) 2018; Jamieson & Talwalkar → AISTATS 2016 (PMLR 51); CUPED → WSDM 2013
  proceedings (was mis-typed as a journal).
- **Title casing** protected for esQueranto, LIGO, PyTheus, Pykat and Adam.
- **Report text:** "pruned" → "simplified" for GraviTune designs (abstract, Sec. 5, Fig. 4 caption).

The original bibliography is in git history (before this commit).
