# Reusing optimised designs across gravitational-wave interferometer topologies

Run `make` here to build the paper from the saved figures and tables with
latexmk, pdfLaTeX and BibTeX. Run `make bundle` to package the sources and
compiled bibliography. The archive builds with two passes of pdfLaTeX.

## Locating a result

Table 2 uses repository batch prefixes. In [numbers.json](numbers.json),
look up `runs[variant][case]` for the full batch and key. For example,
`runs["donor-192-halving"]["r4-c3"]` identifies the Figure 1 design.
Under `.journal/day-review-20261011/fused2/data/` in the research checkout,
open `lab/raw/<batch>/<key>/result.json`. This record includes the topology
and optimiser seeds, configuration, source hashes and best design.

[solver-comparison.json](solver-comparison.json) lists the separate matched
solver batches, the metrics in Appendix A and the A100 development comparison.
The [claim ledger](../claim-ledger.md) links the older studies and official data.
The [method notes](../../../../lab/valley/README.md) document differences from VALLEY.

## Recomputing the analysis

Use the repository Python environment and the run records in this checkout.
The analysis uses the loss curves in `result.json` and does not require the
detailed per-query logs. The [source archive](arxiv-upload.tar.gz) contains
only the inputs needed to typeset the paper.

- `make data` reads the run records, saved CPU checks, official Round-4
  export and Adam reruns. It rebuilds the numbers, tables and six figures.
- `rescore_best.py` and `design_data.py` are separate CPU jobs. Run them
  from the repository root as documented in each file. They resume from
  `rescore-best.json` and `design-data.json`. Use a separate working copy
  without those two outputs for a full recomputation from `numbers.json`.
- The matched 48-lane solver analysis uses the earlier independent checks in
  `valley-20261211/r4-best-rescore.json` under the same data directory.
  Timing is from the runs. Rebuilding the document does not run an optimiser.

## Apple Silicon follow-up

Appendix B reports a separate local experiment. The [study and records](../../../research/2026-12-20-lux-matched.md)
include the search clocks, seed pairs, designs and CPU checks. Its table uses the
ten-case means and sample standard errors in the study, outside the four-hour
analysis above. The [Metal runner](../../../../lab/valley_next/metal_match/README.md)
uses the packaged solver interface.

Appendix C covers [adaptive replacement](../../../research/2026-12-20-metal-pools.md)
with the released DIFO 0.3.1 wheel. The [Lux figure audit](../../../research/2026-12-20-lux-figures.md)
separates the published four-hour benchmark from the 24-hour grid and library experiments.
