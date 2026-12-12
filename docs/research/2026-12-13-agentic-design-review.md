# Can an agent or a learned prior improve detector starts?

13 December 2026 · Selected evidence from 2018–2026, with MELVIN as the earlier origin.
The question is whether changing the starts improves the best feasible loss after a fixed local search.
Lower is better. A lane is one local optimization trajectory. A donor is an optimized design from another instance.

**The clearest detector evidence favors donors.** In Ament’s offline ablation [V], replacing refined
donors with Sobol points increased mean loss by 0.58 (Table 2). I found no comparable evidence that a language model improves
starts for a fixed detector optimizer at matched total cost. The strongest donor-free photonics results
below change the search itself. I would test one change to an already functioning design, selected by
the simulator, before training a model or buying further agent rounds.

This note adds physical design evidence to the [method map](2026-12-12-transferable-global-search.md)
and [start analysis](2026-12-12-global-search-gpt.md). It excludes general language-model search algorithms.
The tables describe supported findings in the cited versions. The last column gives my interpretation.
“Matched” always names the unit. It does not imply equal wall time, training cost or information.

## 1. What replaces independent random starts?

A forward simulation predicts what a design does. An adjoint simulation supplies the gradient.
Separate **solved** instances from **synthetic** inputs (random shapes or forward simulations),
**partial** training trajectories and **online** observations from the current target.
A model can contain the equivalent of a donor library even when it ships only weights.

| Work | What enters the search | Budget, comparator and measured outcome | Prior needed | Fit to our problem |
|---|---|---|---|---|
| VALLEY [V] §§3.4, 4, Table 2 | Align refined designs by grid symmetry and copy corresponding parameters | Approximate offline reruns, 48 starts each. Sobol minus refined donors +0.58 (95% interval 0.50–0.67). Public designs as released minus refined +0.07 (0.06–0.08) | Solved, then further refined | Closest start ablation. Sobol is quasi-random. Offline refinement is outside the target clock. The two gaps are not additive. |
| Conditional generative adversarial network (GAN) [G], Figs. 1, 3–4 | Generate metagratings, simulate, refine the best with adjoint gradients | Fig. 3 uses 30 steps on the best 50. Random patterns and deformed training designs are generation controls. Performance falls at extreme angles and short wavelengths | Solved | Count training, screening and polish. The generation control does not receive equivalent local search. |
| Conditional GLOnet [C], Fig. 3 and discussion | One generator shares physics gradients across wavelength and angle | Best of 500 samples per target beat the best of 500 random starts × 200 adjoint iterations on 75% of settings. Authors estimate one tenth the aggregate compute | Online across related targets | Amortization across tasks. Aggregate cost estimate, no same-clock test on a new topology. |
| Per-target GLOnet [U], §§5.2.1–3, Fig. 4 | Train a fresh distribution using efficiency-weighted adjoint gradients | 63 metagrating targets. 1,000 batches × 100 designs vs 500 random starts × 200 steps. Best efficiency tied or beat multistart on 90% of targets | Online only | Matched training gradient count. Also screens 500 generated devices. Ties count and samples can collapse to one design. |
| Res-GLOnet [R], Figs. 4–5 | Optimize probabilities over materials jointly with continuous thicknesses | Incandescent filter study compares fixed-network GLOnet, memetic and reinforcement-learning designs. Residual network helps on longer stacks. No common end-to-end budget established | Online only | A route to joint discrete and continuous proposals, provided gradients through the relaxation remain useful. |
| Verlan [B], Fig. 2 | Infer a starting material distribution from a wave-physics optimization bound | Best designs give about 5× the optical local density of states of standard topology optimization in the illustrated comparison. Controls include ten random and three homogeneous starts | Online physics solve | Direct physical prior. Computing the bound and different frequency schedules prevent a start-only cost claim. No equivalent detector bound shown. |
| AdjointDiffusion [D], Fig. 1 and “Optimization performance across algorithms”, Fig. 3 | Learn manufacturable geometry from filtered binary noise, then guide denoising with gradients | At 0.224 μm feature length, 100 steps or 200 simulations per run, bend conversion 98.00% (three-seed mean) vs 86.98% for sequential least squares programming and 61.97% for the method of moving asymptotes | Synthetic shapes only | Matched online simulations, different updates and binarization. The prior encodes shape constraints without any solved device. |
| OptoGPT [O], Fig. 4a and training description | Predict a film stack from a spectrum, then adjust thicknesses | On 1,000 validation spectra, mean absolute error 0.0296 for nearest training spectrum, 0.0258 generated, 0.0192 refined | Synthetic, 10 million random stack–spectrum training pairs | A domain transformer trained on forward data. Retrieval and refinement get different work. Targets are realizable by construction. |
| IrisFlow [I], Fig. 4, Notes S2, S9, Table S11 | Conditional flow over materials and thicknesses, diversify, refine ten by L-BFGS-B | At each target’s matched transfer-matrix equivalent cost, lower spectral root mean square error than needle, genetic, swarm and random search on 46/46 targets each. At full budgets only 25/46 vs needle, adjusted p = 0.52 | Mixed random and optimized stacks | Strong online comparison. Training and inference excluded. Random search lacks the same refinement. No isolated flow effect. |
| Chat to Chip [H], Fig. 4, Supplement §§2–3 | Fine-tune a language model to emit metasurface control points | Electromagnetic simulations on unseen targets. A tandem inverse network wins some examples in Fig. S3 despite lower reported diversity | Synthetic random geometries and simulated spectra | Diversity and forward accuracy differ. No subsequent equal-cost multistart test. |
| Meta-neural topology optimization [M], Algorithm 1, Tables 2–3 | Reptile learns shared weights from short compliance optimizations conditioned on strain energy | Mean iterations to convergence in distribution 103.65 vs 149.56 for ordinary neural optimization and 111.26 for standard optimization. Out of distribution 126.57 vs 154.67 and 110.89 respectively | Partial trajectories, no solved library | A useful transfer test. Standard optimization overtakes it under distribution shift. Training took 3 h 35 min on an A100. |
| Learned warm starts [W], §6.3.1, Table 6a | Predict solver state to minimize residual after a short unroll, or regress to solutions | Quadcopter quadratic programs, residual 0.001. Mean iterations 2,262 cold, 1,416 previous solution, 277 with 60-step residual training, 5,728 with 15-step training | Partial for residual, solved for regression | Training horizon can reverse the result. Convex residual convergence supplies no guarantee for feasible basin discovery. |
| VeLO [L], Figs. 7–8, §§4.3.6–8 | Meta-learn updates over training tasks | Matches tuned Adam on Decision Transformers. Some larger language-model runs diverge before extra weight decay. Separate gains on crystal energy prediction | Prior training tasks | Learns how to step. Predicting material properties and optimizing a physical design have different endpoints. |

**What survives the budget check?** [V] isolates the starting library most closely. [U] matches the
main gradient work, [D] the online simulation count and [I] a calibrated simulator cost. None of these
last three estimates the gain from replacing only the initial points in a fixed local solver.
In [I] Note S9, median error drops from 0.060 before refinement to 0.027 after it. Giving the same
refinement to random starts is the missing control. In [M] and [W] the outcome is time to a tolerance.
For an amortized claim report offline cost, per-target cost and the number of future targets sharing it.
If per-target savings are nonpositive, repeated use cannot repay training on cost alone.

## 2. What does closing the loop add?

| Work | Agent action | Budget, comparator and measured outcome | Prior needed | Fit to our problem |
|---|---|---|---|---|
| MELVIN [E], Fig. 1, and projective simulation [P], Fig. 2 | Reuse optical subassemblies, then learn which element to place next | [P] averages over 100 agents at 120,000 element placements each in Fig. 2b. Learned policy finds more distinct interesting experiments than random search with or without composed actions | Online memory | A matched discrete discovery count. “Interesting” is defined by the state criterion. No continuous loss comparison. |
| THESEUS [T], Fig. 2, and PyTheus [Y], Fig. 11 | Optimize weighted graphs, remove edges, reoptimize and check the target state | [T] retries initial conditions on failure. [Y] demonstrates diverse tasks under explicit graph constraints. Neither figure estimates a matched gain over random continuous starts | No solved library required | Test which change a working design tolerates. A fixed detector grid allows parameter edits, not arbitrary graph deletion. |
| Quantum meta-design [Q], arXiv Fig. 3 and “Successful meta-design” | Infer programs that generate families of experiments from state sequences | Four hours of sampling per target class on an RTX 6000. Correct extrapolations for 6 of 20 classes. Other programs fit only supplied examples | Synthetic programs and states | Test the generated rule on new sizes or topologies. Valid code alone says little. |
| SciMuse [S], Fig. 4b | Condition idea generation on concept pairs | Mean interest on a five-point scale 2.350 for predicted high-citation pairs, 2.446 random pairs, 2.414 titles-only GPT. No demonstrated advantage over titles alone | Literature graph | Prior selection can optimize the wrong proxy. This measures human interest. |
| AI-Mandel [A], Figs. 3–4, §3 | Revise ideas and repair PyTheus instructions after errors | 739 successful implementations in 804 attempts, 184 of 187 ideas implemented at least once. Authors discuss seven selected ideas. Removing SciMuse or idea memory affects diversity | Literature, prior ideas and a specialist solver | Repeated trials and human selection. An implementation is a successful solver run, not an independent discovery. |
| Coscientist [F], Fig. 6c–d, Extended Data Fig. 3 | Use observations to choose reaction conditions | In Suzuki dataset replay, up to 20 iterations, GPT-4 beats the tested Bayesian optimizer on normalized best yield. Ten extra example yields improve the first guess but final curves converge with and without examples | General model, optional observations | Feedback can erase the head start. The optimization comparison uses historical yields. Training exposure is unknown. |
| ChemCrow [K], arXiv Figs. 2–4 | Call chemistry tools and execute plans | Experts prefer tool-supported answers on difficult tasks. The model judge can prefer fluent errors from tool-free GPT-4. Experimental demonstrations lack a matched search baseline | Specialist tools and data | Use a deterministic physical score. This comparison values tool access as well as reasoning. |
| The AI Scientist [J], Tables 3–5, §8 | Modify code, run experiments and write reports from templates | Implementation failures across templates. An earlier prompt produced invented ablations when results were missing | Seed code and baseline | Recompute metrics from raw rows independently of the agent’s report. |
| A-Lab [X, XC], corrected Fig. 2, discussion and Outlook | Start from literature recipes, use measured phases to revise synthesis | 36 of 57 targets obtained. Active learning improved yield for nine, including six with zero initial yield. Four apparent successes were inconclusive on reanalysis | Historical recipes and calculated structures | Observed rescue under additional attempts. No equal-attempt random retry arm. Use the corrected counts. |
| Physical dye testbed [Z], Tables 1–2, Fig. 6 and Appendix B | Probe center and corners, fit response models, then refine | 48 iterations per campaign. Agent reaches measurement tolerance at 10, 23, 11 vs Bayesian optimization at 21, 34, unreached. One run per method per target | No campaign history, pretrained agent | Bayesian optimization spends 12 initial trials at random. A fixed corner design plus regression could explain much of the gain. |
| Robotic chemistry stress test [GQ], Figs. 3–4 | Plan workflows and respond to physical results | Experts labeled 151 of 4,608 assigned trials executable. In a separate five-round campaign, feedback led to local edits but no change of analytical method. A human intervened on recovery | Instrument specifications and feedback | Distinguish proposing an executable plan from carrying it out and improving it. |
| Agentic photonics [AP], Fig. 2, §S2.1 | Change bend family, add taper and offset, sweep parameters | Within 50 simulations, transmission rises from 89.96% for the starting circular bend to 97.51% | Engineering brief, literature and simulator | The baseline is the initial design. A scripted sweep of the same families was not matched. |
| SkillPCF [SP], Tables 2–3, §B.1 | Learn when to retrieve and revise fiber design skills | Visual Llama4-Scout success 61.22% vs 47.55% without adaptive controller. Separate MiniMax-M2.5 comparison 82.35% at 1.02 verification calls per query vs random 92.90% at 100 evaluations and Nelder–Mead 91.80% at 135 | Expert design traces, including successes | The ablation supports the controller within that package. Absolute success favors simple methods with more calls. Verification and search counts differ. |
| Antenna design [AN], “Results of the two benchmarks”, Fig. 3 and Table I | Diagnose a resonance and change conductor geometry | Across the second benchmark’s three reported designs only C exceeds 50% efficiency at every evaluation frequency in both solvers | General agent, design constraints and solvers | Independent simulation checks the artifact. No equal-budget comparison against a fixed geometry search. |
| OpticsLab [OL], §§4.4–5.1, Tables 4 and 6 | Operate simulated optics with hidden errors and report calibrated measurements | Best pass rate 55.0% over 200 tasks. Expert scripts had ground-truth development feedback and privileged initialization in three labs | Public instruments for agents, additional information for references | Procedural knowledge and a correct calibrated result separate. The expert scripts establish reachability. |

Agents can choose a representation, repair invalid instructions, interpret observations and change models.
The strongest tests compare policies on the same budget [P, Z] or remove one component [SP].
Even these leave open whether the resulting rule, once written down, needs a language model at execution.
For K1, freeze that rule and give it the same job record. Compare against both a restart and continued search.

## 3. What did Krenn’s group actually try on detectors?

- **Representation.** A quasi-universal interferometer (UIFO) embeds alternative layouts in a continuous
  optical network [D1] §II.B, Fig. 1. This changes which configurations are expressible. It does not make
  high-performing settings common. [D2] separates representation, simulation, objective and exploration.
- **Global search.** Urania [D1] §II.E, Fig. 2 starts with thousands of random configurations, optionally
  augmented by solutions for other frequency bands. It runs 1,000 local searches in parallel using an adapted quasi-Newton method (BFGS).
  Better pool members are more likely to be chosen under Boltzmann sampling. Small perturbations, replacement
  by improvements, repeated selection after convergence and a parallel simplify-and-return loop keep search going.
  The plotted plateaus and jumps describe selected histories. They do not prove a specific escape mechanism.
- **Comparator.** [D1] §§II.E–III reports roughly 1.5 million CPU hours and 50 designs beating human
  designs under the paper’s modeled objectives, with a band-tuned Voyager reference. There is no matched
  random-only versus cross-band versus simplification ablation there. The zoo is a collection of outcomes.
- **Differometor.** Klimesch [D3] §4.3 randomizes components and orientations, then screens 1,000 parameter
  vectors per setup (100 for grid size five). Raw uniform values in [−10, 10] pass through a sigmoid before
  scaling. Adam with clipping starts from the best initial loss. This differs from physical-box uniform
  sampling and from fully optimizing every candidate. Chapter 5 lists learned initialization as future work.
- **Heritage.** GraviTune [D4] records the random pool size, parent run and whether a simplified design
  supplied a warm start. The [organizers’ broadband dataset](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/dataset/README.md#hdf5-layout)
  retains parent identifiers. Deduplicate by ancestry as well as topology symmetry when testing transfer.
  These records establish available inputs, without quantifying each input’s causal effect.
- **Open question.** In the [local workshop notes](../../.journal/2026-12-12-mario-krenn/README.md)
  at 35:21–36:05 Krenn identifies initialization as a limitation and leaves the best approach open.
  This is a paraphrase of incomplete live captions, without audio. It supplies neither a numerical result
  nor an endorsement of a particular algorithm. [V] is an independent competition study.

## 4. Which donor-free test should come next?

**Local evidence.** I recomputed the [K1 primary readout](../../lab/valley_next/k1/readout.py) on
[retained c3 logs](../../.journal/day-review-20261011/fused2/data/lab/raw/) in b188, b186 and b187
(directory suffix `-i075-r4/r4-c3-s1771295559/`). The jobs share topology seed 872225868,
optimizer seed 1771295559 and runner hash prefix `ac8e8a60`. Each logged 96,000 full-grid rows.

| Start law | Feasible at first query out of 96 | Best feasible loss | Median among 24 finalists |
|---|---:|---:|---:|
| Uniform b188 | 12 | −0.405 | +0.410 |
| GPT b186 | 96 | +0.402 | +0.414 |
| Fable b187 | 86 | +0.071 | +0.401 |

Only one uniform finalist crossed zero. This is one exposed case.
The [protocol](2026-12-12-k1-protocol.md) and [round-one brief](../../lab/valley_next/k1/AGENT_TASK.md)
allow the agents to see discarded points from a separate 192 × 500 target probe.
[STATUS](../../STATUS.md), December 12 at 16:55 and December 13 at 02:30–02:55 Sydney, records about
225 additional off-target evaluations and preloaded context for Fable. Job rows match, total information
and costs differ. The December 13 10:10 entry makes b177 wider uniform recycling the relevant long-run
donor-free comparator. The agent comparison remains confined to c3. No round-two result is assumed.

### Proposed test A. Select a single tolerated change, then release it

Borrow the simplify-and-reoptimize operation from [T, Y, D1], with a fixed topology and a local
solver that can undo the edit. The hypothesis is that a change to one coupling can help a lane leave the
plateau while keeping the other settings intact. Internal optical powers can still change.
The primary comparison tests the value of **measuring which edit to use**.
This is a new post-competition experiment. It does not change either K1 agent brief.

1. Reuse the 24 uniform b188 finalists’ accepted `final_bounded` points, including infeasible ones.
   In [result.json](../../.journal/day-review-20261011/fused2/data/lab/raw/b188-i075-r4/r4-c3-s1771295559/result.json)
   (SHA-256 prefix `4580db2443dfd31f`), I counted at least 15 reflectivities strictly between 0.1 and 0.9
   in every lane with `queries == 2000`. Thus the proposed screen fits these records. No edit was evaluated.
2. Per parent, sample 12 such sites without replacement using a recorded seed. For each, change just
   that reflectivity to the nearer bound inset by 0.001 of its interval. Keep the tuning. Score all 12
   separately on the full grid. Preselect a random index before scoring. Reject invalid files explicitly.
3. **Selected** restarts at the edit with lowest feasible sensitivity, or lowest penalized loss if none
   is feasible. Break ties by site order. **Random** restarts at the preselected edit from the identical
   probe set. Both get 500 fresh VALLEY rows per parent with paired streams, fresh curvature and no cuts.
   **Intact** restarts at the unchanged point for 512 rows. The last arm spends the probe allowance on local search.
4. Planned per-arm cost after the shared prefix is 24 × (12 + 500) = 12,288 rows, including a fresh
   start evaluation. Reusing the probe scores across selected and random saves work but charge both.
   That gives 108,288 rows per policy with the prefix. Include all feasible probes and prefix observations
   in the policy minimum. Also report the best post-restart loss per parent, how often the edit survives,
   failures to find feasibility and the number of distinct improving parents. Compare the minimum feasible
   loss over the whole policy first. Report paired parent differences separately, with missing pairs.
   A shared incumbent can hide a change in the distribution of child outcomes.
5. If selected beats random **and** intact on the policy minimum and gains recur across parents,
   repeat on fresh topology orbits with independent optimizer seeds, a continuation control carrying
   the optimizer state, and direct uniform search at equal elapsed time. If both edits help equally, drop the selection cost. If both lose to
   intact, prioritize continuation. A noisy result leaves the short-horizon question open. A late gain
   still needs a longer test against b177’s policy and donors at the [four-hour objective](../scoring.md).

Only the rule transfers. A thin-film replication would move one interior thickness toward its permitted
minimum, rescore the spectrum, then release all thicknesses. Match the same random-edit and intact
controls on held-out target bands. No optimized stack or learned weight crosses between domains.

### Proposed test B. Isolate the agent’s second decision

For each agent separately use its own frozen first round. Run a fixed control that restarts all 96
accepted endpoints in original lane order, with fresh optimizer state and the same cuts. This prices the
value of simply accumulating local work. For a stronger control freeze the top 24 by per-lane best
feasible sensitivity, give each an intact start and three distinct seeded edits from test A’s rule
without screening, and report any ineligible parents before running. Compare family coverage explicitly.

The [revision brief](../../lab/valley_next/k1/AGENT_TASK_R2.md) allows reuse of endpoints and forbids
new evaluations during revision. Reconstruct per-lane minima from feasible `sensitivity` rows grouped
by `lane`. The [job notes](../../STATUS.md) flag the log’s `best` as job-wide despite the brief.
Keep round one’s incumbent. Report each policy against 192,000 job rows, plus 96,000 target probe rows
for a from-scratch comparison, plus separate proxy calls, preparation time and inference cost.
Compare to independent uniform search with that full allowance. Retain parent identifiers, source hashes,
topology and optimizer seeds. If the agent only beats its own first round, attribute no gain to revision.
If a rule performs comparably on replication, use the rule. Fresh orbit-level differences and uncertainty are needed for a transfer claim.

## Verified references

Links identify the versions used for the locators. For arXiv-only entries the year is that of the cited
version, irrespective of later publication. Journal metadata follows the publisher, Crossref or arXiv
journal record. [D2] is an abstract-only framing check. [D3] and [D4] are primary non-journal sources,
verified from the thesis title page and the dataset authors’ citation respectively. Neither lists a DOI there.
The workshop recollection is local context. No unpublished talk claim is presented as a paper result.

- [V] S. Ament (2026). [VALLEY: Saddle-Free Quasi-Newton Search for Gravitational-Wave Detector Design](https://arxiv.org/abs/2612.12932v1). arXiv.
- [G] J. Jiang et al. [Freeform Diffractive Metagrating Design Based on Generative Adversarial Networks](https://arxiv.org/abs/1811.12436v2). arXiv, first posted 2018, [ACS Nano (2019)](https://doi.org/10.1021/acsnano.9b02371).
- [C] J. Jiang and J. A. Fan (2019). [Global optimization of dielectric metasurfaces using a physics-driven neural network](https://arxiv.org/abs/1906.04157v2). arXiv.
- [U] J. Jiang and J. A. Fan (2019). [Simulator-based training of generative models for the inverse design of metasurfaces](https://arxiv.org/abs/1906.07843v4). arXiv.
- [R] J. Jiang and J. A. Fan (2020). [Multi-objective and categorical global optimization of photonic structures based on ResNet generative neural networks](https://arxiv.org/abs/2007.12551v1). arXiv.
- [B] P. Chao, A. Amaolo, S. Molesky and A. W. Rodriguez (2025). [Bounds as blueprints: towards optimal and accelerated photonic inverse design](https://arxiv.org/abs/2504.10469v1). arXiv.
- [D] D. Seo et al. (2025). [Physics-guided and fabrication-aware inverse design of photonic devices using diffusion models](https://arxiv.org/abs/2504.17077v1). arXiv.
- [O] T. Ma, H. Wang and L. J. Guo (2024). [OptoGPT: A Foundation Model for Inverse Design in Optical Multilayer Thin Film Structures](https://arxiv.org/abs/2304.10294v2). arXiv.
- [I] Z. Li et al. (2026). [Flexible Inverse Design of Optical Multilayer Coatings Using Discrete-Continuous Flow Matching](https://arxiv.org/abs/2607.08392v2). arXiv.
- [H] H. Zhang, L. Kang, S. D. Campbell and D. H. Werner (2026). [Chat to Chip: Large Language Model Based Design of Arbitrarily Shaped Metasurfaces](https://arxiv.org/abs/2509.24196v2). arXiv.
- [M] I. Kuszczak, G. Kuś, F. Bosi and M. A. Bessa (2026). [Meta-neural Topology Optimization: Knowledge Infusion with Meta-learning](https://arxiv.org/abs/2502.01830v2). arXiv.
- [W] R. Sambharya, G. Hall, B. Amos and B. Stellato (2023). [Learning to Warm-Start Fixed-Point Optimization Algorithms](https://arxiv.org/abs/2309.07835v1). arXiv.
- [L] L. Metz et al. (2022). [VeLO: Training Versatile Learned Optimizers by Scaling Up](https://arxiv.org/abs/2211.09760v1). arXiv.
- [E] M. Krenn et al. (2016). [Automated Search for new Quantum Experiments](https://doi.org/10.1103/PhysRevLett.116.090405). Physical Review Letters 116, 090405. [Fig. 1 version](https://arxiv.org/abs/1509.02749v2).
- [P] A. A. Melnikov et al. (2018). [Active learning machine learns to create new quantum experiments](https://doi.org/10.1073/pnas.1714936115). PNAS 115, 1221–1226. [Fig. 2 version](https://arxiv.org/abs/1706.00868v3).
- [T] M. Krenn, J. S. Kottmann, N. Tischler and A. Aspuru-Guzik (2021). [Conceptual Understanding through Efficient Automated Design of Quantum Optical Experiments](https://doi.org/10.1103/PhysRevX.11.031044). Physical Review X 11, 031044. [Fig. 2 version](https://arxiv.org/abs/2005.06443v3).
- [Y] C. Ruiz-Gonzalez et al. (2023). [Digital Discovery of 100 diverse Quantum Experiments with PyTheus](https://doi.org/10.22331/q-2023-12-12-1204). Quantum 7, 1204. [Fig. 11 version](https://arxiv.org/abs/2210.09980v2).
- [Q] S. Arlt et al. (2026). [Meta-designing quantum experiments with language models](https://doi.org/10.1038/s42256-025-01153-0). Nature Machine Intelligence 8, 148–157. [Analysis version](https://arxiv.org/abs/2406.02470v2).
- [S] X. Gu and M. Krenn (2026). [Generating Interesting Scientific Ideas using Knowledge Graphs and LLMs: Evaluations with 100 Research Group Leaders](https://arxiv.org/abs/2405.17044v4). arXiv.
- [A] S. Arlt, X. Gu and M. Krenn (2025). [Towards autonomous quantum physics research using LLM agents with access to intelligent tools](https://arxiv.org/abs/2511.11752v1). arXiv.
- [F] D. A. Boiko, R. MacKnight, B. Kline and G. Gomes (2023). [Autonomous chemical research with large language models](https://doi.org/10.1038/s41586-023-06792-0). Nature 624, 570–578.
- [K] A. M. Bran et al. (2024). [Augmenting large language models with chemistry tools](https://doi.org/10.1038/s42256-024-00832-8). Nature Machine Intelligence 6, 525–535. [Analysis version](https://arxiv.org/abs/2304.05376v5).
- [J] C. Lu et al. (2024). [The AI Scientist: Towards Fully Automated Open-Ended Scientific Discovery](https://arxiv.org/abs/2408.06292v3). arXiv.
- [X] N. J. Szymanski et al. (2023). [An autonomous laboratory for the accelerated synthesis of inorganic materials](https://doi.org/10.1038/s41586-023-06734-w). Nature 624, 86–91, corrected text.
- [XC] N. J. Szymanski et al. (2026). [Author Correction: An autonomous laboratory for the accelerated synthesis of inorganic materials](https://doi.org/10.1038/s41586-025-09992-y). Nature.
- [Z] T. Qin et al. (2026). [A Physical Testbed for Self-Driving Laboratories: Comparing Bayesian and Agentic Optimization in a Minimal Closed-Loop Color Formulation Task](https://arxiv.org/abs/2611.11690v1). arXiv.
- [GQ] L. Guo et al. (2026). [Stress-testing large language model agents in a robotic chemistry laboratory](https://arxiv.org/abs/2607.23045v1). arXiv.
- [AP] P. Kharel, A. Khavasi, X. Chen and T. W. Hughes (2026). [Autonomous agentic design for photonics](https://arxiv.org/abs/2606.00915v1). arXiv.
- [SP] S. Chen, T. Shu and S. Ren (2026). [Learning Design Skills as Memory Policies for Agentic Photonic Inverse Design](https://arxiv.org/abs/2605.29421v1). arXiv.
- [AN] D. Mair and D. Baumgarten (2026). [Antenna Design at a Turning Point - Giving general-purpose AI agents the freedom to choose their tools](https://arxiv.org/abs/2611.37276v1). arXiv.
- [OL] H. Qian et al. (2026). [OpticsLab: Can LLM Agents Run Laboratory Experiments?](https://arxiv.org/abs/2612.13082v2). arXiv.
- [D1] M. Krenn, Y. Drori and R. X Adhikari (2025). [Digital Discovery of Interferometric Gravitational Wave Detectors](https://doi.org/10.1103/PhysRevX.15.021012). Physical Review X 15, 021012.
- [D2] J. Klimesch et al. (2026). [Designing physics experiments with artificial intelligence](https://doi.org/10.1038/s41586-026-10898-6). Nature 657, 47–58.
- [D3] J. Klimesch (2025). [Implementation of a Differentiable Interferometer Simulator for Gravitational Wave Detector Discovery](https://www.artificial-scientist-lab.ai/theses/jonathan-klimesch-master-thesis.pdf). Technical University of Munich, physics master’s thesis.
- [D4] J. Klimesch and M. Krenn (2026). [GraviTune Dataset](https://github.com/artificial-scientist-lab/GraviTune-Dataset#initialized_from), version 0.1. See Data Fields and Practical Notes.
