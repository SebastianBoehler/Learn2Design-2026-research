# Domain evidence for learning an optimizer or a starting prior

Supplement to the September7 research block. Literature analysis only; no
training, new simulator evaluation or new experiment allocation.

## A direct photonic optimizer comparison

Morrison and Ma compared 24 optimizers on mode splitting and wavelength
demultiplexing, with seven shared initializations per size. Their comparison
uses wall-clock phase budgets. Adam variants and Fromage performed strongly;
learning the LR did not consistently improve Adam, although some other methods
benefited. Good individual devices and consistent mean performance differed.

Their meta intervention adjusts only LR, with four design iterations per outer
update; other hyperparameters remain fixed. The alternative uses cosine
annealing and warmup independently within four design phases. Thus this is not
learned control versus a fixed LR, nor a reset-policy experiment. Its phases also
change parameterization and fabrication objectives, unlike our fixed recipe.

Our inference: dynamic LR should beat a strong schedule on the relevant endpoint
before we add a learned controller. This paper supports that comparison design,
not a conclusion that optical meta-learning universally fails. It also reports
weak early/final performance correlation, especially for effective optimizers.

Source: [published paper, DOI10.1063/5.0238444](https://doi.org/10.1063/5.0238444),
read in its [full paper copy](https://www.researchgate.net/publication/387705428_Efficiency_of_machine_learning_optimizers_and_meta-optimization_for_nanophotonic_inverse_design_tasks).
Publisher HTML/PDF access failed in this block. The author's
[official code repository](https://github.com/Ma-Lab-Cal/photonicsOptComp)
independently establishes the implementation's provenance.

## A learned initialization can depend on its optimizer

Meta-neural topology optimization learns a reusable neural-field initialization
using Reptile across structural design tasks. Its revised study finds that
strain-energy-conditioned initializations transfer to standard MMA optimization,
whereas unconditioned ones can harm it. Training uses ten inner steps; testing
uses a convergence criterion within 10–200 iterations. The authors explicitly
distinguish that stopping criterion from proof of optimality and report limits
under task-distribution shift.

Our inference: a donor or learned initializer should be judged by what the actual
downstream optimizer reaches, not just its initial loss. Conditioning on meaningful
physics may transfer better than optimizer-specific adaptation shortcuts. However,
their strain-energy field is not an available optical feature by analogy alone;
we would need a justified representation from documented public context and
logged Objective outputs. Their iteration savings do not establish four-hour
optical gains.

Source: [Kuszczak et al., revised preprint](https://arxiv.org/html/2502.01830v2),
especially the method, computational cost and cross-optimizer transfer appendix.

## Connection to the available corpus

The local [dataset contract](../../dataset/README.md) contains 29,650 optimized
setups, including topology strings, variable-length physical vectors, powers,
50-frequency sensitivities and parent provenance. These are useful material for
proposal learning. They are not 29,650 independent four-hour action comparisons.

Topology strings and parameter-role correspondence can condition a proposal;
the current rank-4 donor mechanism already uses such structure. Merely averaging
vectors from different layouts can mix physically unrelated coordinates. A
learned prior needs explicit role alignment or a topology-aware representation,
and grouped splits that keep related topology/parent data together.

Saved corpus losses use 50 frequencies. Their values are not automatically the
current evaluator's accepted scores or labels for terminal continuation benefit.
A forecast of good final designs and a forecast of improvement after a particular
action are different learning problems. Both ultimately require validation under
the real budget and feasibility rules.

## Practical implication

There are three separate opportunities: learn a better starting distribution,
learn when to continue/replace a search, or learn a better local update rule.
The first can exploit corpus data; the second requires action/continuation data;
the third requires optimization tasks and a transfer check. None becomes
validated by borrowing the word "meta" from one of the others.

For this submission cycle, finish the causal LR comparison and choose one narrow
intervention within the validated portfolio. Preserve the broader learned-prior
and learned-update questions for a training and confirmation budget that can
actually establish transfer.
