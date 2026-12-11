# HX1 protocol: can an agent search over start/search methods reach the leaders' early depth? (November 26, 2026)

**Correction (2026-12-11).** The throughput estimate is from the four-hour S2fT rerun, which logged 23.75× the evaluations. The lock-share estimate is from the 1,500-step PF1 intervention. H2H found a larger transplant advantage at four hours, and first place's official curve reaches about −0.92 by two hours. [Claim ledger A3, C4 and E2–E3](../publications/preprint-202612/claim-ledger.md)

Written before any HX1 score was seen. The owner approved building and launching the pilot on November 26
("yes build and launch the pilot") with a budget of at most 80 USD of model calls at list price and at most
40 A100-hours on Leonardo (`aifac_p02_1675`). We stop and report before either is exceeded.

## Question

On the official Round 4 cases asuka and wzyfromhust are at −0.87 after 15 minutes and seament at −0.47 at 30 and −0.78
at 60; our S2fTX with the fast engine and lib-v4 (H2H ctl) is at −0.35 after 60 minutes. Established: the library's
value is mostly the phase lock, written-in series chains add nothing, chain length is not the ceiling, and throughput
closes about a quarter of the gap. That the rest is a start or structure problem (for example the readout network) is a
hypothesis. HX1 asks whether an agent that writes whole search methods, scored on the fast exact simulator, finds a
method family that reaches deeper early than our controls, and whether the anti-narrowing harness (assigned families and
a stagnation switch) covers more method families than one long-context agent, which in our own history narrowed onto
one incumbent for four weeks.

## Candidate interface and evaluation

- *Candidate:* a Python module defining `search(ctx)`. `ctx` offers batched loss-and-gradient evaluation on the fast
  engine in the sigmoid chart (`ctx.eval_z`) and in bounded values (`ctx.eval_x`), bounds, parameter keys with their
  physical kind and KL1 role, lib-v4 donors outside the target's own C4 orbit with the positional transplant, a
  helper that writes every tuning to resonance at the bound (PF1's resonly), S2fT's Adam pieces, an RNG and the
  remaining wall-clock budget. Code: `lab/hx1/` (`context.py`, `evaluator.py`, `task.py`).
- *Scoring is the harness's:* every row the candidate evaluates passes through `ctx`, which records the best feasible
  merit against wall time since process start, compile included, as on the official clock. A candidate cannot report a
  score. When the budget ends, the next evaluation raises and the process is also killed 120 s later.
- *Sandbox:* a static check rejects imports outside numpy/scipy/math/standard helpers, attribute names starting with an
  underscore, and `open`, `exec`, `eval`, `compile`, `__import__`, `getattr`, `setattr`, `globals`. The evaluation runs
  in its own process with a time limit on Leonardo compute nodes, which have no outbound network.
- *Engine:* `differometor_fast.make_fast_objective(seed, kind='root')`, one jitted vmapped value-and-grad with 64 rows
  per call (`fused2/skeleton_moves.make_grad_eval`), frozen `fused2` modules hash-equal to Leonardo's copy.
  No persistent compilation cache.

## Development and held-out cases

- *Development:* Round 3 c2 (seed 650941223) and Round 3 c4 (seed 1363760596) from `fused2/r3cases.txt`. Agents get
  feedback only here.
- *Held out:* the ten official Round 4 topologies (`fused2/r4cases.txt`). Only the final candidates below are run there.
- *Development budget:* 15 minutes per evaluation, scored by the best feasible merit at 15 minutes, averaged over the two
  development cases. Deviation from the brief (15 and 30 minutes with a 30-minute budget): the debug QOS that keeps the
  rounds moving allows at most 30 minutes per job, and the normal queue holds jobs for many hours. The development score
  therefore targets the 15-minute checkpoint, where the leaders' advantage is largest.
- *Held-out budget:* 30 minutes per evaluation on the normal QOS, scored at 15 and 30 minutes.

## Training data and low-fidelity grids (owner guidance, November 26, before the protocol was frozen)

- *Offline training:* a candidate may define `prepare(train)`, run once per evaluation process before the scored clock,
  capped at 600 s; its wall time is recorded per evaluation as training cost and its GPU time is inside the job's
  A100-hours. `train` (`data/hx1-20261126/train-v1.json`, built by `lab/hx1/build_train.py`) holds the 939 lib-v4
  donors and the public dataset's 820 3x3 designs with saved loss below 0 (organizers' repository, MIT), with the C4
  orbits of all 20 Round 3 and Round 4 case topologies removed (80 topologies), so no model trains on held-out or
  development topologies.
- *Frequency schedule:* `ctx.eval_z_lowfi(Z, nfreq)` evaluates the same loss on a coarse 5-, 10- or 25-point grid
  over the same band (`make_fast_objective(..., problem_kwargs=dict(n_frequencies=nfreq), allow_unverified=True)`,
  no change to solver numerics). These merits are never scored: every score and every selection uses the full
  50-point objective. The first call per grid compiles a second engine inside the candidate's budget. This is a
  research facility; the official challenge Objective API does not expose it.
- *Watchdog:* a candidate that stops evaluating is stopped 90 s after its budget (status `overrun`, the trace up to
  then is kept). Identical resubmissions within an arm reuse the earlier result without a GPU run.

## Arms (same worker model, 20 rounds each)

Workers are Sonnet 5.5 through the local `claude -p` CLI with no tools, MCP or settings, as in the blog harness. Both
arms see the same task text (`lab/hx1/task.py`), which states the problem, the interface, the established lessons and the
development scores of the two controls.

1. **long:** one resumed session; after each round the worker sees its own result (scores per case, errors).
2. **steered:** stateless calls with the archive summary (every earlier attempt: family, title, score). Rounds 1–14 assign
   each of the fourteen substantive families once, in an order shuffled once (seed 20261126). Rounds 15–20 follow the
   deterministic stagnation controller: a normal round refines the incumbent (its code is shown); after k = 2 rounds with
   neither a new family nor a better best development score, the next round is an explore round with the incumbent
   family banned; an explore result that beats its family's previous best is followed by an exploit round on it.

Families, fixed before any scored run and used by a blind labeller (Opus 5.5, sees title, mechanism and code only, never
the arm or the round; definitions in `lab/hx1/families.py`): LIB library/transplant variants; PHYS physics-constructed
starts from first principles (resonance conditions, power routing); READOUT readout/signal-extraction network
construction; LOCK resonance/lock handling; CHART physics-reshaped coordinates (tunings relative to the nearest
resonance); GEN learned generative models over designs conditioned on topology (flow matching, flows, diffusion);
SURR learned surrogates; MF multi-fidelity or reduced-model screening and racing; FREQ coarse-to-fine frequency
schedule; FLOOD flooding/great deluge (Dueck 1993); DYN inertial or noisy annealed dynamics (heavy ball, Langevin,
HMC); GLOBAL other global stochastic search; POP population/evolutionary; QN quasi-Newton/second order; OTHER (also
plain multistart). CHART, GEN, FREQ, FLOOD and DYN were seeded at the owner's request; brute-force multistart is one
family among others, not the default. The labeller gives one primary and an optional secondary family.

The task text (`lab/hx1/task.py`) carries the established physics with its sources (PF0/PF1 lock and routing, PZ1
lock at the bound, KL1 joint share, GC1 continuation failure, final-round gap, Check A) and a short verified
literature brief: AlphaEvolve (Novikov et al., 2025), ShinkaEvolve (Lange et al., arXiv 2509.19349: island archives,
novelty rejection, bandit LLM choice) and FML-bench v2 (arXiv 2510.10472: a greedy hill-climber nearly matches tree
search; switching to broader exploration on stagnation was best).

## Controls

- *Development, same evaluation:* `lab/hx1/controls/lib_halving.py` (HV1's `lib` arm: every lib-v4 transplant, rungs
  100/300/1000 steps keeping a quarter, then the best 16 in 500-step blocks) and `resonly_halving.py` (HV1's `resonly`
  starts with the same schedule), run once at 15 minutes on both development cases before round 1.
- *Held out, cited:* H2H ctl (S2fTX + lib-v4, fast engine, Leonardo A100) at 15 and 30 minutes from
  `data/h2h-20261105/raw`, and HV1's resonly and lib arms at 15 and 30 minutes once their 1-hour runs finish. Caveat:
  S2fTX's schedule is built for four hours, and HV1 runs a 1-hour schedule; both are cited at the same wall-clock marks.
- *Leaders:* seament, asuka and wzyfromhust at 15 and 30 minutes (`data/official-round4/checkpoints.csv`,
  conservative upper bounds, H100; the official H100 is about 10 % faster for this workload).

## Held-out selection (fixed now)

1. The best development candidate of each arm (two candidates).
2. If GPU budget remains, the best development candidate of the best-scoring family not already selected.
Ties go to the earlier round. The selected modules are frozen by SHA-256 before the held-out jobs are submitted.

## Measures and readout

- Per candidate: development score at 15 minutes per case, status, family (primary, secondary), cost.
- Per arm: families covered over the 16 rounds, the dominant family's share, identical resubmissions, best development
  score by round, best candidate per family.
- Held out: per case, best merit at 15 and 30 minutes for each selected candidate; paired differences over the ten cases
  against H2H ctl, HV1 arms and seament, with bootstrap 95 % intervals over cases. Effect sizes, no pass/fail cutoffs.
- Cost: model-call USD from the CLI's reported list cost (ledger; the calls run on the owner's claude.ai plan through
  `claude -p`, so this is an API-equivalent figure), A100-hours as Slurm elapsed time times four GPUs per node, plus
  `prepare` seconds per candidate. Development rounds stop when the next round could take total A100-hours above 27,
  keeping 13 for the held-out runs.
- *Clusters:* development rounds on Leonardo `aifac_p02_1675`, `boost_usr_prod`, QOS `boost_qos_dbg`, one node per
  round (4 evaluations). Held-out runs on Leonardo `normal` QOS, or on ML Cloud Galvani (authorized November 26,
  account and partition recorded at submission after the `docs/operations/mlcloud.md` preflight) if its queue is
  shorter; all held-out candidates of one comparison run on one cluster. Job IDs in `fused2/leonardo/submitted.txt`.

## How results will be read

- If a family beats the controls at 30 minutes on the held-out cases by more than its uncertainty, we propose a four-hour
  confirmation to the owner; it is not run without approval.
- If no candidate beats the library control on held-out cases, agent-written search methods at this scale do not find
  the missing early-depth mechanism, and the coverage comparison remains the pilot's result about the harness.
- **Limits.** Two development cases select on noise; 16 rounds per arm is one replicate per arm, so arm differences are
  descriptive. A 15-minute development target may favour methods that are fast but shallow at 30 minutes.

## Smoke (before this protocol was committed; not scored)

Debug job 65311661 (240–300 s budgets, one A100 each, `cuda:0` verified): the library control ran (0.127 at 300 s on
Round 3 c2, 25,362 rows, engine setup 41 s, first evaluation at 136 s); a raising candidate returned its traceback;
the 5- and 10-point grids built and compiled in about 86 s each and their merits correlate 0.999 and 1.000 with the
50-point merit on 42 feasible transplants (mean offsets −0.12 and −0.05). A never-evaluating candidate hung until we
cancelled the job; the watchdog above was added afterwards and is smoke-tested in the first development job.
