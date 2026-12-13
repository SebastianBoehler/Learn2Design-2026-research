# LLMs as optimizers and search operators: what the literature implies for the K1 agent cell (Dec 13, 2026; tag `llm-opt`)

Scope: language models used as optimizers, as variation operators inside a search, and as sources of starting
points or priors, 2020–2026, read against our agent cell ([K1 protocol](2026-12-12-k1-protocol.md),
[round-1 task](../../lab/valley_next/k1/AGENT_TASK.md), [round-2 task](../../lab/valley_next/k1/AGENT_TASK_R2.md),
[STATUS](../../STATUS.md) entries of December 12–13). It extends the
[map of 25 global-search families](2026-12-12-transferable-global-search.md) and does not repeat it. Agentic science
and LLM priors for physics design are covered in the parallel note `2026-12-13-agentic-design-review.md`. No runs
were made for this note. Statements about papers are **cited** with the section or table they come from; statements
about our runs are **measured** and taken from STATUS; the fit column and §§2–6 are our reading.

## Summary

1. **We found no paper that tests starting points proposed as coordinates by a language model for a gradient-based
   local optimizer on a continuous problem above about 20 dimensions with a budget of 10⁴ evaluations or more.** The
   positive warm-start results are for hyperparameter and configuration tuning with 5–100 evaluations [Liu24a,
   Zha23, Sen24]. Our cell (about 190 coordinates, 96,000 gradient queries per job) is outside the tested regime, so
   K1 is a measurement and not a replication.
2. **Language models that emit coordinates directly lose their advantage as dimension and data grow** [Yan23, Lan24,
   Sch25b, Cha25, Sen24, Hua24]. The results in large continuous spaces come from models that write a program (a
   search heuristic, an initializer, a generator) that a cheap inner loop then runs [Nov25, Geo25, vSt24, Sho24].
3. **Gains have three sources: domain knowledge placed in the prompt, recombination of elite solutions, and
   code-level heuristics.** Controlled comparisons attribute most of the measured gain to the first and to the choice
   of search space, and little to the complexity of the loop [Gid26, Zha24, Hua26, Geo25].
4. **Cost accounting is not standardized.** Program search counts LLM samples, Bayesian optimization counts trials,
   molecular design counts oracle calls, agent benchmarks count wall time with best-of-k. Reported per-run budgets
   span more than two orders of magnitude and are usually the best of an unstated number of runs [Xin26, Ove26].
5. **Greedy continuation is the documented default of a language model that reads its own history** [Kri24b,
   Sch25a, Yan26, Wan26]. Our round-2 agents did the same. The fixes that work are structural (islands, resets,
   quotas, summarized feedback), not instructions. Refinement is not wrong in itself [Zha26], but our runner already
   refines for free, so the agent's value has to come from edits the runner cannot make.
6. **The baseline an agent must beat is the same loop without the model**: independent resampling at equal total
   evaluations, the stock runner given the same extra rows, and a fixed rule fed the same record [Gid26, Zha24,
   Sri26]. Uniform starts alone are a necessary control and the literature calls them an inadequate one.

## 1. Map

Budgets and baselines are as each paper reports them. "LLM samples" are generated candidates; "evaluations" are
calls of the objective.

| Method | Idea | Evaluation budget and baseline | Fit to our problem |
|---|---|---|---|
| OPRO [Yan23] | meta-prompt holds the best 20 solutions with scores, the model writes 8 new ones per step | linear regression in 2 variables, small TSP; authors state it is not meant to beat gradient methods and that long problem descriptions and bumpy landscapes break it (§3, Limitations) | A 190-number design with a stiff landscape is the stated failure case. |
| LLM as numeric optimizer, evaluated [Guo23b, Hua24, Liu23] | the model plays gradient descent, hill climbing or an evolutionary operator on numbers | small problems; performance falls with problem size and value range [Guo23b]; "subpar performance in pure numerical tasks", better where prompts carry heuristics [Hua24, abstract] | Do not ask the agent for raw coordinates as its contribution. |
| EvoLLM [Lan24] | the model proposes the mean of an evolution strategy from sorted, discretized past solutions | BBOB at 3 and 5 dimensions, 10 dimensions only by splitting coordinates into blocks; baselines random search and Gaussian hill climbing (§5.1, §6) | Blocks cannot use correlations between coordinates, which carry our resonance and face structure. |
| LLAMBO [Liu24a]; LLM for HPO [Zha23] | zero-shot warm start, in-context surrogate and sampler for Bayesian optimization | 74 tuning tasks; 5 initial points, 25 trials; warm start beats random, Sobol and Latin hypercube, mostly in the first trials (§4); private and synthetic data as a memorization check (§7). [Zha23]: 10 evaluations, 32 tasks, GPT-4 Turbo beats random search on 81 % (§4.1) | The closest precedent for "LLM proposes starts". Low dimension, tiny budgets, hyperparameters the model has seen described many times. |
| Warm starts for software configuration [Sen24, Sri26] | the model writes initial configurations, a sequential optimizer continues | 49 tasks; warm starts help at low and medium dimension, Gaussian processes win at high dimension [Sen24, abstract]; knowledge helps the start-up only when checked, and a budget ≤ 24 labels [Sri26] | Direct evidence that warm-start value falls with dimension and that unchecked knowledge adds nothing. |
| HOLLM, LLINBO, SemanticOpt [Sch25b, Cha25, Mei25] | restrict the model to subregions; fall back to classical BO; fine-tune on BO traces | model-simulated uniform sampling is biased already in 2 and 8 dimensions (Fig. 1); synthetic tests to 20 dimensions, 50 iterations [Sch25b]; LLM advantage "diminishes as data accumulate" [Cha25, §2] | A model does not cover a box. Coverage has to come from a random generator, the model chooses where. |
| Prior injection without a model: πBO, WS-CMA-ES [Hva22, Nom20] | a user prior on the optimum's location reshapes the acquisition or the initial distribution | hyperparameter benchmarks; convergence kept under a wrong prior [Hva22] | The clean way to state our face prior: a start distribution that a rule can also produce. |
| ADO-LLM, LEO [Yin24, Bra24] | model proposes viable analog-circuit or shape designs, BO or elitist selection refines | circuit sizing [Yin24]; Rosenbrock from 2 to 25 dimensions, engineering cases with 4–16 variables, against gradient-based and gradient-free methods [Bra24, §3.3–3.4] | Simulator-in-the-loop design, low dimension. Same pattern as LLAMBO. |
| MolLEO [Wan24]; sober BO study [Kri24a] | the model is the crossover and mutation operator of a genetic algorithm over molecule strings | 10,000 oracle calls on the PMO benchmark [Gao22]; best on 15 of 23 tasks against Graph-GA and others (Table 1). [Kri24a]: LLM features help BO over molecules only with domain-specific pretraining | Best matched-budget evidence that a model beats a random operator. Discrete, text-native representation. |
| ELM, LMX [Leh22, Mey24] | model as mutation (code diffs) and as few-shot crossover; LMX is read as an estimation-of-distribution step (§5.1) | open-ended code domains, symbolic regression, sentences | Our analogue is recombining face patterns or sub-blocks of elite lanes, with a random-flip control. |
| FunSearch [Rom23] | evolve one function inside a fixed skeleton; islands, the worse half reset from the best; 2 parents per prompt | about 10⁶ LLM samples; cap set at n = 8 found in 4 of 140 experiments | Width and resets carry it. A hit rate of 4 in 140 is reported openly, which is rare. |
| EoH, ReEvo, MCTS-AHD, HSEvo [Liu24b, Ye24, Zhe25, Dat24] | evolve thought plus code; add reflections; tree search; explicit diversity | 2,000 LLM queries [Liu24b, §4]; 100 heuristic evaluations, with problem names hidden as a contamination control [Ye24, §6–7]; ReEvo's reflections score well and lose diversity [Dat24] | Loop designs for our rounds; see §4. |
| LLaMEA [vSt24, vSt25a, Yin25] | elitist (1+1) loop in which the model writes a whole optimizer; feedback is one aggregate score | 100 LLM calls per run, 5 runs; each candidate run 216 times at 10,000 evaluations on BBOB at 5 dimensions, checked at 10 and 20; baselines CMA-ES, tuned CMA-ES, DE (§IV–VI). [Yin25]: multilayer photonics, prompts with problem description and "algorithmic insight" | The nearest optics case. The model designs the search, numbers come from the search. |
| AlphaEvolve [Nov25, Geo25] | evolve whole files; MAP-Elites plus islands; rich context | "thousands of LLM samples" against FunSearch's millions (Table 1), up to about 100 compute-hours per candidate (§2.4), totals not reported; ablations on 2 tasks, 3 seeds (§4, Fig. 8). Matrix multiplication started from a gradient-based solver and the model edited initializer scale, loss and optimizer (§3.1) | The model changed how a gradient method is initialized by editing code, and did not propose points. "Search mode": each candidate is a heuristic with a fixed time budget that starts from the best construction so far [Geo25, §1.3]. |
| ShinkaEvolve [Lan25] | parent sampling, novelty rejection, bandit over models | circle packing record with 150 samples | Sample efficiency came with an expert prompt; see [Gid26] below. |
| LLM-SR, Eureka [Sho24, Ma23] | the model proposes a discrete structure (equation skeleton, reward code); a numeric optimizer or RL fits the continuous part | symbolic regression benchmarks; 29 RL environments | The division of labour that fits us: structure from the model, coordinates from VALLEY. |
| GEPA [Agr25] | reflect on execution traces in language; keep a Pareto front of candidates over instances | prompt optimization, budgets in rollouts | Keep a front over families and cases, not one global best. |
| Critiques [Zha24, Sim25, Gid26, Hua26] | benchmark the loop against simple loops | (1+1)-EPS competitive with FunSearch, EoH and ReEvo at 10,000 samples, 9 models, 5 runs (§4.2); Best-Fit ranks first over 5 evolved heuristics on 6,064 bin-packing instances (Fig. 2d); independent sampling or sequential conditioned sampling matches each pipeline at equal budget, and the prompt's domain knowledge changes sample efficiency (§4.1); a (1+1) loop with strong priors ranks best in 5 of 6 settings | Defines our baselines (§5). |
| Evaluation practice [Ove26, Xin26, vSt25b] | report the seeds × iterations frontier; allocate calls by bandit | 40 seeds × 200 iterations, rankings change with budget [Ove26]; costs from about 150 calls to 204,800 candidates per run, best of unstated runs [Xin26] | Defines our reporting (§3). |
| In-context exploration [Kri24b, Sch25a, Nie24, Yan26, Wan26] | bandit and search studies of what models do with their own history | only GPT-4 with reasoning and an externally summarized history explored adequately [Kri24b]; greedy choice leaves up to 55 % of actions untried in small and medium models [Sch25a]; context pollution and mode collapse in evolving agents [Yan26] | Explains round 2 (§4). |
| Trajectory analysis [Zha26] | 15 models, 8 tasks | strong optimizers are local refiners; novelty does not predict outcome | Refinement is not the error; duplicated refinement is. |
| Meta-design [Arl26] | the model writes code that generates whole families of quantum-optics experiments | — | Krenn-group precedent for "propose a generator"; detail in the parallel note. |

## 2. Starting points in continuous, high-dimensional, simulator-based problems against program search

**What is tested.** Proposals of points or priors by a language model are tested where the dimension is small, the
variables have names the model has read about, and the budget is tens of evaluations. LLAMBO's warm start replaces
5 random initial points and is followed for 25 trials [Liu24a, §4]; [Zha23] uses 10 evaluations; LLINBO reports that
the model helps early and that the advantage shrinks as data accumulate [Cha25, §1–2]; warm starts for software
configuration stop helping at high dimension [Sen24]. OPRO's authors name long problem descriptions and rough
landscapes as limits [Yan23, §3]. EvoLLM reaches 10 dimensions only by treating blocks of coordinates
independently [Lan24, §5.1]. HOLLM shows that a model asked for uniform samples does not fill even a square
[Sch25b, Fig. 1]. We found no study at our scale, and we did not find a negative one either. This is a gap in
what we could locate, not a proof that no such study exists.

**What works at scale is indirect.** In program search the model never writes the solution vector. It writes a
function, and a cheap deterministic process produces and scores the numbers: a priority function in FunSearch, a
whole optimizer in LLaMEA, a time-boxed search heuristic in AlphaEvolve's search mode, where "a single, slow LLM
call … can trigger a massive cheap computation" [Geo25, §1.3]. The case nearest to ours is AlphaEvolve's tensor
decomposition: the starting program was a gradient-based solver with an initializer, a loss and Adam, and the
accepted edits changed the initialization scale, the loss and the hyperparameter sweep [Nov25, §3.1, Fig. 4]. The
model improved initialization for a gradient method by changing the law that draws the starts.

**Where gains come from.**

- *Domain knowledge in the prompt.* The same pipeline with and without expert hints gives "drastically different
  results" [Gid26, §4.1]. AlphaEvolve users report a sequence of length 200 without advice and 380 with one hint,
  and a case that needed known construction code to make progress [Geo25, problem sections]; they add that results
  were best in the hands of a subject expert (§4). Checked knowledge helps the start-up phase and unchecked
  knowledge does not [Sri26]. For molecules, only domain-pretrained models help [Kri24a].
- *Recombination of elites.* Few-shot prompting with several parents acts as crossover [Mey24]; two parents beat one
  in FunSearch [Rom23, Methods]; MolLEO's operator beats Graph-GA's at equal oracle calls [Wan24]. These are discrete
  representations in which a meaningful splice exists.
- *Code-level heuristics.* The largest claims (new bounds, faster kernels) come from here, with the caveat of the
  critiques: simple loops match complex ones at equal budget, and the search space and evaluator, both fixed by
  people, set the ceiling [Gid26, §4.3; Zha24].

**For our cell.** The agents already behave as the literature suggests they must: they wrote families and recipes
(56 Fabry–Perot Michelsons, rule-built variants), not 18,240 independent numbers. The round-1 result on c3 (uniform
−0.405, Fable agent +0.071, GPT agent +0.402, each cell's best set by one or two lanes; **measured**) is one case
and reads as noise. The GPT cell's textbook recipe stalled on the +0.4 shelf in all 56 lanes (**measured**), which
is a prior from published detector designs meeting a landscape where that prior is the common shelf. The literature
gives no reason to expect a point prior to carry through 96,000 queries. It supports asking the model for what a
fixed rule cannot express: a start law as a program, structural edits of elites, and hypotheses about which faces
matter.

## 3. Cost accounting, and how to report the agent cell

**Units in use.**

| Field | Unit held equal | Examples |
|---|---|---|
| Program and heuristic search | LLM samples (generated candidates) | 10⁶ [Rom23], 2,000 [Liu24b], 10,000 [Zha24], 100 evaluations [Ye24], 100 calls [vSt24], 150 [Lan25] |
| Bayesian optimization, tuning | objective evaluations (trials) | 25 [Liu24a], 10 [Zha23], 50–100 [Sch25b, Cha25]; model calls usually not charged |
| Molecular design | oracle calls, reported as area under the best-so-far curve | 10,000 [Gao22, Wan24] |
| Agents | wall time and best-of-k, sometimes API cost | 2 h and 8 h with best-of-k [Wij24]; API budget, evaluations or wall time by domain [Gid26] |

Inner compute is often left out. A LLaMEA candidate costs 216 runs of 10,000 evaluations [vSt24, §IV]; an
AlphaEvolve candidate may use about 100 compute-hours [Nov25, §2.4] and total compute is not given, which is why
[Gid26, Table 1] excludes it from comparisons. More parallel threads reach a result sooner at a higher total number
of model calls, and a cheap model needed about twice the calls of a large one on one problem [Geo25, §3.1–3.2].
[Xin26] and [Ove26] document the consequences: single hand-picked configurations, best of an unstated number of
runs, and method rankings that invert between one seed and forty.

**No standard exists.** The defensible common practice is the one from molecular design and from [Ove26]: fix the
unit that is scarce in the application, report the whole best-so-far curve against it, and report the distribution
over independent repetitions.

**Recommendation for our report.** Our scarce unit is objective rows on the target topology; we keep matching jobs
and rows. Around that we report three ledgers and one curve.

1. *On-target rows*, cumulative over rounds (96,000 per round, as the protocol already does), with re-used end
   points counted at the rows that produced them.
2. *Information*, which is not matched and should be stated as a quantity and not only as a caveat: rows of
   development runs the agent was allowed to read, the rejects' losses, simulator source, and for round 2 its own
   job record. The algorithmic cells use the rejects' coordinates only.
3. *Agent cost*: model and version, sessions run and sessions reported, wall seconds, tokens or USD, objective
   evaluations made by the agent (zero by rule), operator interventions.
4. *Curve and distribution*: best feasible loss against cumulative on-target rows for every cell, and for the agent
   the spread over k independent sessions with k stated. One session per case is one draw of a stochastic method.

The claim we can then make is of the form "at N on-target rows, with the listed off-target information, the agent
cell differs from uniform by d ± s over cases and sessions". We should not write that the cell is matched in
budget without the word "on-target".

**Contamination.** The UIFO representation and optimized detector designs are published, so a model's physics prior
may include them. ReEvo hides problem names to separate design ability from recall [Ye24, §6]; LLAMBO adds private
and synthetic tasks [Liu24a, §7]. Experiment E5 below is our version.

## 4. Loop designs that worked, and what they suggest for rounds 2 and later

**Archives and parents.** FunSearch keeps islands, periodically discards the worse half and reseeds each from a
best program, and shows the model two parents [Rom23, Methods]. AlphaEvolve combines MAP-Elites with islands; in
its ablation, feeding the same initial program repeatedly ("no evolution") is worse than using the archive, as are
removing context and removing the larger model [Nov25, §4]. Against this, [Gid26] finds that independent sampling
or one round of conditioning matches the full pipelines at equal budget on most problems, [Zha24] that an elitist
(1+1) loop is competitive, and [Hua26] that a (1+1) loop with a strong starting algorithm ranks first. Reading the
two together: feedback helps, and the simplest loop that uses feedback captures most of what is measured.

**What feedback to show.** OPRO shows the best 20 solutions sorted by score and asks for 8 per step for stability
[Yan23, §5.1, §5.3]. The one configuration that explored adequately in [Kri24b] had the history summarized outside the
model into sufficient statistics; raw histories failed even with reasoning. ReEvo adds short reflections comparing
two candidates and a running long-term reflection [Ye24]. GEPA reflects on traces and keeps every candidate that is
best on some instance [Agr25]. LLaMEA feeds back one aggregate score and an error trace [vSt24].

**Diversity.** Collapse onto the current best is the reported default: suffix failures in bandits [Kri24b], greedy
action choice despite correct stated reasoning in small and medium models [Sch25a], anchoring on the current
hypothesis and "context pollution" in evolving agents [Yan26], diversity collapse under selection pressure [Wan26],
good scores with low diversity from reflection [Dat24]. Systems that avoid it do so by construction: islands and
resets [Rom23], niches [Nov25], novelty rejection [Lan25], temperature ladders [Wan26], tree search that revisits
weaker nodes [Zhe25]. In the other direction, [Zha26] finds that the best model-optimizers are local refiners and
that novelty helps only near good regions, and [Ove26] that the best split between width and depth depends on the
task.

**Our round 2.** Both agents moved to their own best lanes: Fable wrote 39 continuations of 7 deep lanes and 57
end points or edits of end points; GPT kept 14 points and wrote 60 variations around four leaders, 10 narrowed arm
couplers and 12 long detector-cavity transfers (**measured**, STATUS December 13). This matches the literature's default. In our landscape it is also
partly justified, because a lane's level is inherited (transfer note §1). The difficulty is that halving and
resuming already continue good lanes at no model cost. A continuation by the agent is therefore credited only if it
beats the runner's own continuation at equal cumulative rows (E3).

**Suggestions for later rounds.**

- *Fix the composition outside the agent.* For example a third continuations, a third structural edits of elites,
  a third new families, plus control rows (E2). The quota is an island rule; the agent fills each part.
- *Summarize the record for the agent.* Per family: lanes, survivors at each cut, quartiles of depth, faces
  released and acquired, radius state. Keep the raw log available, lead with the table.
- *Ask for a generator.* A seeded program that draws the 96 starts lets us draw twice, run the law on other
  topologies, and compare it with the algorithmic laws on equal terms (E6). It is also the form in which a result
  would transfer, which is the claim the paper needs.
- *Use the agent as an operator on elites.* The Fable agent's observation that every lane leaving the shelf drove
  2–6 masses to the floor is a hypothesis about a discrete edit. Test agent-chosen edits against random edits of
  the same parents (E4).
- *Prefer several short independent sessions to one long chain* until E7 says depth pays [Ove26, Xin26].
- *Reset rule.* Drop the worse half of families each round and refill from the best and from fresh ones [Rom23].

## 5. Which baseline an agent must beat

Uniform starts at equal rows are necessary. [Zha24, §1] lists "random search or simple heuristics" as the
inadequate baselines of this literature, and [Gid26] shows what the adequate ones look like. For our arm:

1. **Single round.** Uniform (U), and the best fixed rule given the same input file (HL, HF). The rule is the
   analogue of the zero-cost baseline that tied the expert-prompted model in [Sri26].
2. **Independent resampling at equal total rows.** For r rounds, the best of r independent U jobs (the "IID"
   baseline of [Gid26]). This is the control for any adaptive arm and it costs r jobs per case.
3. **The runner's own continuation.** The stock allocation given the same cumulative rows from the round-1 state.
   Round 2 must beat this to show that reading the record added anything.
4. **The same loop with a non-model operator.** A script that builds round 2 from the same record: top end points
   with jitter, random face flips of elites, or a cross-entropy update of face frequencies (generation 2 of the
   transfer note). This is MolLEO against Graph-GA, and LLaMEA against CMA-ES, in our setting.
5. **A diversity method, only for a diversity claim.** MAP-Elites over face-pattern or power-route niches.
6. **Donor starts as a reference** for what prior information is worth at this horizon (median −0.52 at 2,000
   queries against +0.37 to +0.42 for uniform; **measured**, protocol). They are a ceiling, not a competitor.

CMA-ES with restarts on raw start coordinates is not informative here: the transfer note's test T5 already shows
that distribution learning on start coordinates fails, and a population of 190-dimensional starts cannot adapt
within the few generations that 96-lane jobs allow. On face bits it is baseline 4.

Two conditions from the evaluation papers apply to every comparison. The primary readout, the best of 96 lanes, is
an extreme value, so its job-to-job spread under an unchanged law has to be measured before a difference is read
(E1). And the agent is stochastic, so a result is a distribution over sessions [Ove26, Xin26].

## 6. Cheap experiments for the agent arm

A K1 job is 96,000 rows, about 0.35–0.57 A100-h (protocol). Agent sessions took 160–2,409 s (**measured**).

| | Experiment | Cost | Decision it changes |
|---|---|---|---|
| E1 | **Null spread of the readout.** Free part: resample 96-lane subsets from b173 (192 lanes) and b174 (384) at their first rung. Paid part: U on c3 with three further optimizer seeds. | 0 + 3 jobs | Whether a single-case difference such as −0.405 against +0.071 can be read at all, and how many cases or sessions a contrast needs. |
| E2 | **Control rows inside agent jobs.** Reserve 24 of the 96 rows for uniform starts with U's stream; read survival at the 500-query cut, where all 96 are funded, and depth of funded lanes after. | 0 extra | Gives a paired comparison inside one job. If agent rows do not outlive control rows at the cut, later rounds have nothing to build on. |
| E3 | **Continuation control for round 2.** A script builds 96 starts from each agent's round-1 record (finalist end points, the rest by rank, small jitter); also the best of two independent U jobs at 192,000 rows. | 2–3 jobs per case | Whether round 2 adds anything beyond what continuation and resampling give. If not, rounds change form (quota, operator) or stop. |
| E4 | **Agent edits against random edits.** Same parents from round 1; one set with the agent's structural edits (for example the mass-to-floor copies), one with the same number of random face flips. | 2 jobs | Whether the agent is a better mutation operator than chance on this landscape. Decides whether round 3 is built around edits. |
| E5 | **Blind task.** Round 1 with parameter keys replaced by opaque names and the topology string withheld; bounds, scales and polar partners kept. | 1 session + 1 job per case | Separates physics prior and recall from statistics on the rejects. If blind equals informed, the cell's information advantage is the rejects, which HL already uses. |
| E6 | **Generator, two draws, two other cases.** The agent submits a seeded program; we draw twice on its case and once on two held-out cases with no new session. | 4 jobs | Whether the agent's output is a transferable start law or case-specific points; gives the draw-to-draw spread. |
| E7 | **Width against depth, replayed.** From existing logs compute the expected best for k jobs × q queries per lane by subsampling lanes [Ove26]. | 0 | Whether further rows at this horizon are better spent on more rounds or on more independent jobs. |
| E8 | **Session spread.** Three fresh sessions per model on one case, round 1. | 3 jobs per model | Whether the Fable–GPT difference is a model effect or session noise, and what k to report. |

Order: E1, E7 and E2 cost nothing or little and set the scale for the rest; E3 decides the form of the adaptive
arm; E4–E6 decide what the agent is asked for. None of these reads the four-hour value. The protocol's caution
stands: the literature's prior effects are measured at small budgets, and a start law that matters at 2,000 queries
may matter more or less at four hours.

## 7. Limits of this note

We read the cited sections of the papers marked with section numbers above. The following are cited from abstract
and metadata only: [Dat24, Gao22, Hva22, Ma23, Mei25, Nie24, Nom20, Sho24, vSt25a, vSt25b, Wan26, Wij24,
Yan26, Yin24, Zhe25, Arl26]. Venues are taken from arXiv comments or Crossref where stated and were not checked
against proceedings. The numbers quoted from [Sch25a] are for models of 2–27 billion parameters and may not
describe current frontier models. The search was not systematic; the absence in Summary point 1 is what several
targeted searches returned.

## 8. References (metadata checked against the arXiv API or Crossref on December 13, 2026)

[Agr25] Agrawal et al., GEPA: Reflective Prompt Evolution Can Outperform Reinforcement Learning, arXiv:2507.19457 · [Arl26] Arlt, Duan, Li, Xie, Wu, Krenn, Meta-designing quantum experiments with language models, Nat. Mach. Intell. 8:148 (2026), doi:10.1038/s42256-025-01153-0, arXiv:2406.02470 · [Bra24] Brahmachary et al., Large Language Model-Based Evolutionary Optimizer: Reasoning with elitism, arXiv:2403.02054 ·
[Cha25] Chang, Azvar, Okwudire, Al Kontar, LLINBO: Trustworthy LLM-in-the-Loop Bayesian Optimization, arXiv:2505.14756 · [Dat24] Dat, Doan, Binh, HSEvo, AAAI 2025, doi:10.1609/aaai.v39i25.34898, arXiv:2412.14995 · [Gao22] Gao, Fu, Sun, Coley, Sample Efficiency Matters: A Benchmark for Practical Molecular Optimization, arXiv:2206.12411 · [Geo25] Georgiev, Gómez-Serrano, Tao, Wagner,
Mathematical exploration and discovery at scale, arXiv:2511.02864 · [Gid26] Gideoni, Risi, Gal, Simple Baselines are Competitive with Code Evolution, arXiv:2602.16805 · [Guo23b] Guo, Chen, Tsai, Lin, Towards Optimizing with Large Language Models, arXiv:2310.05204 · [Hua24] Huang et al., Exploring the True Potential: Evaluating the Black-box Optimization Capability of Large Language Models,
arXiv:2404.06290 · [Hua26] Huang, Ye, Shahane, Bäck, van Stein, From Heuristic Selection to Automated Algorithm Design: LLMs Benefit from Strong Priors, arXiv:2603.02792 · [Hva22] Hvarfner et al., πBO, arXiv:2204.11051 (ICLR 2022) · [Kri24a] Kristiadi et al., A Sober Look at LLMs for Material Discovery, arXiv:2402.05015 (ICML 2024) · [Kri24b] Krishnamurthy, Harris, Foster, Zhang, Slivkins, Can
large language models explore in-context?, arXiv:2403.15371 (NeurIPS 2024) · [Lan24] Lange, Tian, Tang, Large Language Models As Evolution Strategies, arXiv:2402.18381 · [Lan25] Lange, Imajuku, Cetin, ShinkaEvolve, arXiv:2509.19349 · [Leh22] Lehman et al., Evolution through Large Models, arXiv:2206.08896 · [Liu23] Liu, Chen, Qu, Tang, Ong, Large Language Models as Evolutionary Optimizers,
arXiv:2310.19046 (CEC 2024) · [Liu24a] Liu, Astorga, Seedat, van der Schaar, Large Language Models to Enhance Bayesian Optimization, arXiv:2402.03921 (ICLR 2024) · [Liu24b] Liu et al., Evolution of Heuristics, arXiv:2401.02051 · [Ma23] Ma et al., Eureka, arXiv:2310.12931 (ICLR 2024) · [Mei25] Meindl et al., SemanticOpt, arXiv:2510.25404 · [Mey24] Meyerson et al., Language Model Crossover, ACM Trans.
Evol. Learn. Optim. 4(4):1–40 (2024), doi:10.1145/3694791, arXiv:2302.12170 · [Nie24] Nie et al., EVOLvE, arXiv:2410.06238 (ICML 2025) · [Nom20] Nomura et al., Warm Starting CMA-ES for Hyperparameter Optimization, arXiv:2012.06932 (AAAI 2021) · [Nov25] Novikov et al., AlphaEvolve: A coding agent for scientific and algorithmic discovery, arXiv:2506.13131 · [Ove26] Oved, Pony, Naparstek, Barzelay,
Evolution or Illusion? Rethinking Evaluation in LLM Evolutionary Search, arXiv:2609.19799 · [Rom23] Romera-Paredes et al., Mathematical discoveries from program search with large language models, Nature 625:468–475, doi:10.1038/s41586-023-06924-6 · [Sch25a] Schmied, Bornschein, Grau-Moya, Wulfmeier, Pascanu, LLMs are Greedy Agents, arXiv:2504.16078 · [Sch25b] Schwanke et al., Improving LLM-based
Global Optimization with Search Space Partitioning, arXiv:2505.21372 · [Sen24] Senthilkumar & Menzies, Can Large Language Models Improve SE Active Learning via Warm-Starts?, arXiv:2501.00125 · [Sho24] Shojaee et al., LLM-SR, arXiv:2404.18400 (ICLR 2025) · [Sim25] Sim, Renau, Hart, Beyond the Hype: Benchmarking LLM-Evolved Heuristics for Bin Packing, arXiv:2501.11411 (EvoApplications 2025) ·
[Sri26] Srinivasan & Menzies, What Should an LLM Know? Knowledge-Guided Warm Starts for Software Optimization, arXiv:2611.23331 · [vSt24] van Stein & Bäck, LLaMEA, IEEE Trans. Evol. Comput. 29:331–345 (2025), doi:10.1109/TEVC.2024.3497793, arXiv:2405.20132 · [vSt25a] van Stein, Vermetten, Bäck, In-the-loop Hyper-Parameter Optimization for LLM-Based Automated Design of Heuristics, ACM Trans. Evol.
Learn. Optim. (2025), doi:10.1145/3731567, arXiv:2410.16309 · [vSt25b] van Stein, Kononova, Yin, Bäck, BLADE, arXiv:2504.20183 · [Wan24] Wang et al., Efficient Evolutionary Search Over Chemical Space with Large Language Models, arXiv:2406.16976 (ICLR 2025) · [Wan26] Wang et al., Towards Diverse Scientific Hypothesis Search with Large Language Models, arXiv:2606.10587 (ICML 2026) · [Wij24] Wijk et
al., RE-Bench, arXiv:2411.15114 · [Xin26] Xing et al., Compute Allocation for Self-Evolving LLMs: From Depth-Breadth to Multi-Armed Bandits, arXiv:2605.29268 · [Yan23] Yang et al., Large Language Models as Optimizers, arXiv:2309.03409 (ICLR 2024) · [Yan26] Yan et al., PACEvolve: Enabling Progress-Aware Consistent Evolution, arXiv:2601.10657 · [Ye24] Ye et al., ReEvo, arXiv:2402.01145 (NeurIPS 2024) ·
[Yin24] Yin, Wang, Xu, Li, ADO-LLM, ICCAD 2024, doi:10.1145/3676536.3676816, arXiv:2406.18770 · [Yin25] Yin, Kononova, Bäck, van Stein, Optimizing Photonic Structures with Large Language Model Driven Algorithm Discovery, arXiv:2503.19742 · [Zha23] Zhang, Desai, Bae, Lorraine, Ba, Using Large Language Models for Hyperparameter Optimization, arXiv:2312.04528 · [Zha24] Zhang, Liu, Lin, Wang, Lu, Zhang,
Understanding the Importance of Evolutionary Search in Automated Heuristic Design with Large Language Models, arXiv:2407.10873 (PPSN 2024) · [Zha26] Zhang, Chen, Portet, Peyrard, What Makes an LLM a Good Optimizer? A Trajectory Analysis of LLM-Guided Evolutionary Search, arXiv:2604.19440 (Findings of ACL 2026) · [Zhe25] Zheng, Xie, Wang, Hooi, Monte Carlo Tree Search for Comprehensive Exploration
in LLM-Based Automatic Heuristic Design, arXiv:2501.08603.
