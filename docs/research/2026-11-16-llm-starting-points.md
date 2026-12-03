# LLM-selected starting points: evidence and Learn2Design fit

**Assessment, 16 November 2026.** An LLM can propose useful optimization
starting points in at least one engineering benchmark. Whether this improves
Learn2Design at its full budget is untested. Weight-space programming motivates
the idea but does not establish it: our design coordinates are physical
parameters, not neural-network weights.

## What the external evidence says

- [Takehi et al., Sparks of Weight-Space Programming](https://rikiyat.github.io/blog/weight-space-programming/)
  report an LLM reading, constructing, and editing networks without gradient
  training. Some small-network cases were one-shot without tools or feedback.
  Its Qwen3.5-0.8B repair used a Python workspace, practice problems and up to
  50 batches of forward passes. MATH-500 rose from 7.9% to 48.1%, largely by
  reducing a pre-existing looping failure. The same report did not establish a
  math improvement for a Gemma model that did not have this failure. These are
  bounded demonstrations, not proof of general numerical optimization ability.
- [Hu et al.](https://arxiv.org/abs/2611.09382) report localized improvements
  across some model-editing tasks, but outcomes varied across trajectories; in
  six of 16, the original weights were retained because candidate gains could
  not be reliably validated. This preprint studies model edits, not physical
  design starts.
- The more direct precedent is [Donald et al., LLMs in Bayesian optimization
  for engineering design](https://itea.org/journals/volume-47-3/incorporating-llms-into-bayesian-optimization/).
  On one discrete four-parameter NACA airfoil problem, the reported LLM-guided
  initialization improved the final normalized best-so-far score by 8.2 points
  over randomized space-filling. Runs used five starts and ten Bayesian
  optimization iterations. The authors generated 50 starting sets per method,
  then ran 20 optimizer seeds per set; they paired initialization comparisons
  across the 50 sets. The authors explicitly leave generalization to continuous,
  high-dimensional problems and other domains open. Training-data exposure is
  unknown. This result is not an 8.2% reduction in Learn2Design loss.
- [BOLT](https://openreview.net/pdf?id=ekmUkRYnkN) fine-tunes an LLM on
  previously optimized tasks to initialize held-out database and peptide
  problems. Its authors report advantages over tested initializers, including
  prior solutions in a small database comparison. Offline training cost and
  discrete task representations limit transfer to our continuous design space.
- A [budget-matched tabular optimization preprint](https://arxiv.org/abs/2606.21641)
  finds that an apparent early LLM advantage came from a shared default seed.
  On those tasks, classical search given that same seed caught up or surpassed
  the LLM advisor. This motivates controlling access to donor information.

## What our evidence already says

[KL1](2026-11-05-kl1-result.md) tested a hand-written role reader, not an
LLM. At 1,500 steps on 20 reused targets, role-specific donor values beat pooled
property values by 0.17 in best merit, but role starts trailed the design
library by 0.31 on all 20. Independently drawing coordinates missed joint
structure; these results do not measure four-hour endpoint performance.

[H2H](2026-11-05-h2h-result.md) compared resonant starts against library
starts at four hours on ten official cases. Resonant-only final loss was 0.41
higher on average, and replacing eight of sixteen library chains with resonant
chains was 0.06 higher. These are tests of those starts, not of an LLM method;
one seed per case and the available reference-hardware differences limit
inference.

## Decision-changing test, proposed only

Give the agent the topology, parameter schema, physical role descriptions,
constraints and a training-only library. Have it produce code that generates
complete, diverse, topology-specific starts and record the prompt, model,
generation inputs, output, source and random seeds. The generator may inspect
each target's public topology and bounds. Its training examples and development
feedback must exclude that target and its symmetry orbit. Check bounds and report
invalid proposals rather than silently repairing them. Evaluate physical
feasibility through the real Objective after logging begins.

Compare on held-out topology families with paired topology and optimizer seeds:
the existing library-based starter, the same prior information implemented as
a non-LLM role/resonance starter, random or space-filling starts, and the
LLM-generated starts. Keep the downstream optimizer, number of chains and
evaluation budget identical. Include an ablation with the same permitted donor
library but no agent-chosen joint structure. If generation occurs during the
scored run, charge its latency and all objective evaluations to the budget;
otherwise report offline generation cost and evaluate its deployment
availability separately. Public-context initialization before logging still
counts toward the total run cap. Use feasible endpoint loss at the intended four-hour
horizon as the primary measure; initial merit and short screens are diagnostics.
Report topology-level paired differences, seed variation and failures. Freeze
selection before an independent confirmation panel. This is a test design, not
evidence that the agent improves Learn2Design.
