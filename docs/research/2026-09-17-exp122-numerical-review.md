# EXP122 numerical review before EXP123

Scope: blocks2/3, both lanes, first two gradient prefixes, final refinement arrays
and selected starts. Sixteen NPZs passed file-SHA and every array-byte-SHA checks.
No nonfinite arrays. Source-bound metadata comes from the retained observation
20260916-223452; selected-start file metadata was extracted only after remote
result SHA matched that receipt. This is not complete EXP122 local raw closure.

Reproducer: `python -m lab.gentle_refinement.numerical_review` (no-clobber output).
Output: `run_data/exp122/gradient-review/numerical-review.json`.

|Comparison|R/R block2|F/F block3|
|---|---:|---:|
|First gradient relativeL2|9.10135e-17|1.01577e-15|
|First gradient max absolute|5.32907e-15|7.58924e-14|
|Predicted first Adam update max difference|1.66389e-12|1.66389e-12|
|Observed second-call candidate max difference|1.66356e-12|1.66356e-12|
|Second gradient relativeL2|1.25212e-10|1.20136e-10|
|Second gradient sign flips|7|7|
|Largest magnitude at a sign flip|2.05246e-19|2.95427e-19|
|Retained best64position RMS difference|1.72636e-6|8.46043e-7|
|Selected16start RMS difference|1.29992e-7|7.65561e-8|

Initial candidate/loss arrays are byte-identical. The NumPy first-update check
uses the actual lr0.2, per-design norm clipping1 and epsilon1e-8; first-step
bias corrections cancel. It is explanatory arithmetic, not a GPU rerun.
Its agreement with the next retained candidates supports numerical amplification
through the existing update, rather than a gross initial-state mismatch.
Sign flips occur vastly below epsilon; counting them alone would overstate them.
Selection arrays differ slightly, not by wholesale reordered starts in these pairs.

Source audit: fresh refinement moments, best-visited retention before each update,
24gradient calls over64candidates, final update not separately scored. Preserve
these conventions in D; do not quietly add an evaluation or change retention.
Inherited evaluator gradients include the existing constraint-penalty semantics;
new code does not replace them. Initial norm clipping and Adam epsilon can amplify
relative perturbations near zero, but this does not establish which later event
caused large four-hour endpoint differences. Time-based search remains a confound.

Recommendation: permit only the preregistered bounded R/D sensitivity check first.
The imposed alternating perturbation uses the larger measured initial relative
norm, not the historical direction. A passing check is mechanistic plausibility,
not a prediction that halving refinement steps improves mean loss. Full4h matched
native/R/213controls and native repeats remain necessary. Failed mechanism stops
without consuming the rest of the allocation on speculative sibling methods.
