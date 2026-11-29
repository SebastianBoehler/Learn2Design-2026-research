"""Method-family taxonomy for the idea-space coverage view. Starter families below; agents add families with
`lab family add` (appended to fused2/data/lab/families.jsonl). `prior` summarises what the repository already spent
on a family before this toolkit (evidence in docs/research/), so coverage is not judged on lab nodes alone.
"""
from . import paths as P

STARTER = {
    "starts-transfer": dict(
        desc="where runs start: library transplants, donor alignment, fresh resonant starts, structural transfer",
        prior="heavy: library transplants are the lock source (Oct 11 review); ST2 structural alignment check",
        lit="warm-starting / transfer in BO (e.g. meta-learned priors), case-based design reuse"),
    "multi-fidelity": dict(
        desc="cheap proxies of the merit: frequency grids, partial solves, low-fi racing",
        prior="medium: 10-frequency grid ranks like the full merit (HX3 checks); FL1 fidelity facts",
        lit="multi-fidelity BO (MF-GP-UCB, BOCA), successive halving with fidelity, Hyperband"),
    "population-racing": dict(
        desc="many candidates raced and pruned: halving, racing, tournament selection",
        prior="very heavy: CT1/GS1 global40 and HX1-HX5 agent methods all converged on library racing",
        lit="successive halving, racing algorithms (F-Race), bandit-based best-arm identification"),
    "stochastic-dynamics": dict(
        desc="noise-driven exploration: annealing, Langevin, tempering, basin hopping",
        prior="light: GS1 anneal40 level with racing (+0.04, CI -0.03..+0.11); ST1 hop arm",
        lit="parallel tempering / replica exchange, SGLD, basin hopping, population annealing"),
    "learned-priors": dict(
        desc="models trained offline on past endpoints that propose starts or moves",
        prior="in progress: GM1 flow-matching start model; HX5 prepare(train) hook",
        lit="flow matching / diffusion over designs, normalizing-flow proposals, amortised optimisation"),
    "structural-moves": dict(
        desc="discrete reconfiguration of a design: component swaps, routing changes, power-route edits",
        prior="light: ST1 shows a family gap at the 3.5 MW limit; ST2 transplant; EBR pilots (Nov 18) negative",
        lit="graph-edit local search, combinatorial BO over structures, evolutionary topology moves"),
    "objective-shaping": dict(
        desc="changing what is optimised en route: penalties, power-efficiency terms, constraint homotopy",
        prior="light: GX1 PE term (pending); ST1 relaxed-limit continuation",
        lit="constraint continuation / homotopy, augmented Lagrangian, quality-diversity descriptors"),
    "restarts-portfolio": dict(
        desc="splitting the clock across independent searches or method portfolios; restart rules",
        prior="light: GX1 SPLIT (pending); CT1 commit timing; IPOP-style restarts untested",
        lit="IPOP/BIPOP-CMA-ES restarts, algorithm portfolios, Luby restart schedules"),
    "local-refinement": dict(
        desc="the gradient tail after hand-over: optimiser, schedule, commit rows",
        prior="very heavy: S2fTX and most September-October campaigns; HX4 schedule edits within null",
        lit="trust-region / quasi-Newton refinements, learning-rate schedules"),
    "diversity-qd": dict(
        desc="explicitly keeping distinct basins/families alive: niching, novelty, quality-diversity",
        prior="light: distinctness by RMS u-distance only in the hand-over",
        lit="MAP-Elites, novelty search, niching / fitness sharing, determinantal point processes"),
}


def extra():
    return {r["name"]: r for r in P.read_jsonl(P.FAMILIES)}


def known():
    return {**STARTER, **extra()}


def add(name, desc, lit=""):
    if name in known():
        raise SystemExit(f"family {name} exists")
    if not name.replace("-", "").isalnum():
        raise SystemExit("family names: letters, digits and dashes")
    from .ideas import now
    P.append_jsonl(P.FAMILIES, dict(name=name, desc=desc, lit=lit, prior="none (agent-added)", t=now()))
