# TU Wien literature leads after Round 2

September 20, 2026. The user suggested that leaderboard winner `actuwien` may be
TU Wien. Exact-name and competition/institution searches did not establish that
identity, a lab affiliation, or the winning method. Do not attribute these papers
to the competitor. TU Wien and the University of Vienna are different institutions.

## Most useful methodological lead: global and local search

Paul Haidegger, *Evolutionary and gradient-based optimization methods in
tensor-LEED* (TU Wien, 2024), thesis. Primary full text:
https://repositum.tuwien.at/bitstream/20.500.12708/209228/1/Haidegger%20Paul%20-%202024%20-%20Evolutionary%20and%20gradient-based%20optimization%20methods%20in...pdf

The study separates basin identification using CMA-ES from local SLSQP refinement,
normalizes/reduces the parameters, and compares bound handling. Partial resampling
performed best among its tested bound treatments. Local-step overshoot required
scaling; covariance-derived scaling is discussed as future work, not a measured
result. Basin hopping was too slow in the tested setup. Evidence is narrow (one
main surface system plus a simple example), not a universal ranking of solvers.

Our inference: phase-specific search and reliable scaling are worth reviewing,
but replacing native Adam with CMA-ES/SLSQP is not supported by this paper alone.
Its speed comparison includes JAX/GPU acceleration against CPU-oriented code;
it cannot establish an optimizer advantage over our already batched JAX baseline.
Any candidate needs an equal-wall-time comparison including handoff and compilation.

## Physics-informed response model and feedback

Calzavara et al., *Optimizing Optical Potentials With Physics-Inspired Learning
Algorithms*, Physical Review Applied 19, 044090 (2023).
https://doi.org/10.1103/PhysRevApplied.19.044090
https://arxiv.org/abs/2210.07776

TU Wien Atominstitut and Automation and Control Institute are explicit author
affiliations. A learned physics-inspired optical model predicts DMD-generated
potentials; iterative learning control applies regularized inverse-response
updates, with offline optimization followed by experimental feedback.
The reported order-of-magnitude improvement is against heuristic optical-shaping
methods. This is target tracking in a different physical system, not Learn2Design
or a comparison against our native gradient optimizer.

Our inference: the transferable idea is structured, regularized response correction
or preconditioning. We already have simulator gradients. A generic surrogate adds
no established benefit unless it improves decisions enough to repay its fitting,
query and inference cost within the official budget.

## Further lead, not substantively reviewed

Viktoria Petersen, *Global optimization and learning for lighting design* (TU Wien,
2024), bachelor thesis, found through the university publication index:
https://www.cg.tuwien.ac.at/research/publications/2024/Petersen_Viktoria-2024-SBO/
Full-text retrieval through the browser tool failed; no performance claim adopted.
The Algorithms and Complexity group publication list was also searched, without
finding a public Learn2Design affiliation or winning-method disclosure.
https://www.ac.tuwien.ac.at/publications/publications-full/

## Agreed standard and next decision

The user explicitly agreed to count progress through complete four-hour gains
against a strong reproducible reference, broader fresh validation, and repeats
when effects are small. Mechanism checks and narrow development wins guide
experiments; they do not establish a hidden-rank prediction. Rank ten is not an
optimization ceiling, because the official winner is better on nine of ten cases.

Keep the Round 2 gap analysis as the starting point. These literature leads are
hypotheses to connect to observed failure modes, not reasons to launch a new
campaign or assume we have reverse-engineered first place. No cloud runs or
external contact were performed for this review.
