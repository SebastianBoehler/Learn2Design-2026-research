"""HX5 worker brief: HX4's v3 family-choice brief moved onto global40's racing module, with GS1/ST1/HX4 facts, the
two-stage score, the learned-prior option (owner update) and the tree-search step texts (draft / improve / debug).
Protocol: docs/research/2026-11-29-hx5-protocol.md.
"""
import importlib.util
from pathlib import Path

import hx5_frame as frame

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("briefs_hx3", HERE.parent / "hx3" / "briefs.py")
_b3 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_b3)
S, parse = _b3.S, _b3.parse

PROBLEM = S["Problem"].split(_b3.PROBLEM_CUT)[0] + _b3.PROBLEM_CUT + """ Good published teams reach about -0.92 at
four hours on the Round 4 topologies."""

METHOD = f"""
## The method you improve: global40, and the one part you write
global40 is our best method (four hours, ten Round 4 topologies: mean -0.662, 0.13 deeper than our submitted method,
0.25 behind the leaders). It has two parts:
1. **Racing module (you write this):** `search(ctx)` runs from the start of the budget until {frame.GLOBAL_FRAC:.2f} of the
   budget; then every evaluation raises a BaseException (do not catch it) and the phase ends. Returning early ends it
   early. Its starts: ctx.transplant_all() = every lib-v5 design outside the target's rotations transplanted onto this
   topology, followed by {frame.FRESH} fresh resonant uniform starts (the last {frame.FRESH} rows; ctx.library[i] belongs to row i
   for i < len(ctx.library)).
2. **Frozen tail:** the hand-over takes the best point of each row index over all full-fidelity ctx.eval_z calls with
   exactly 64 rows (if there was at least one; otherwise the 256 best rows of all full-fidelity calls), then picks 16
   distinct ones (RMS distance in the unit box >= 0.05, best first). These 16 become S2fTX's chains: an Adam loop at full
   fidelity with selection and kicks, a commit check at 0.40 (commit the 4 best distinct locked rows if the best is below
   -0.3) and at 0.58 (commit if anything is locked), then a fused refinement of the committed rows to the end.
So the racing decides WHICH design families the run commits to. Only full-fidelity rows (ctx.eval_z) can be handed
over; low-fidelity rows never are. A racing that hands over nothing feasible leaves S2fTX its own fallback start.
BASE below is global40's racing module verbatim (successive halving on the 10-frequency grid with tunings frozen, then a
full-fidelity re-rank and a 64-row full-fidelity Adam stage).
"""

SCORE = """
## How a proposal is judged (two stages, calibrated by the same code)
- Screen: your module and BASE run on 12 development topologies x 1 seed with a 20-minute budget each (one A100, cold
  clock: engine compile, about 2-3 min for the 10-frequency grid, counts inside the budget; S2fTX's own warm-up does
  not). Score = mean over topologies of (yours - BASE's) final best feasible loss, with a bootstrap 95 % interval.
  Negative = deeper.
- Confirm: a screen score below 0 and below the same-code screen value sends the module to 10 other topologies x 2 seeds
  at 30 minutes. It becomes the incumbent only if that interval lies entirely below the same-code value (and below 0)
  and its confirm score beats the current incumbent's. Same-code values are under Controls: differences of that size
  are noise, and a search that keeps the minimum of noisy scores selects noise, so only confirmed gains count.
- A run with no feasible value (crash, timeout, prepare over its limit) gives the module no score: it is then debugged.
- At the end the incumbent is tested on never-used topologies.
"""

EVIDENCE = """
## Evidence (read this first): the depth gap is a FAMILY gap, not a schedule gap
- Our four-hour Round 4 endpoints (mean -0.69) sit at the floor of their design family. 150 minutes of polish gain only
  0.04; doubling every power limit gains 0.08 more with the same bright components carrying the extra power;
  re-imposing the limit returns to the polish level; single re-routing hops equal polish.
- Our family at the official limits: 4-5 components at the 3.5 MW hard-side limit, about 7 above 1 MW, about 2.5 legs
  (arm between two mirrors) above 3 MW, a series pair through a directional beamsplitter in 8 of 10 designs, tuning lock
  fraction 0.63-0.73. It flattens near -0.73. The leaders reach -0.92 at the SAME limit: a more power-efficient family.
- Marker: a family near -0.73 at the limit that only improves when the limit is relaxed is ours. A target family must
  already be deeper at 3.5 MW (more depth per megawatt).
- How to get into a basin matters less than which basin: annealing instead of racing landed level with racing at four
  hours (it handed over only 2-7 distinct points instead of 16). Single runs overstate effects about twofold; the same
  method can end 0.33 apart on one topology.
- Schedule edits are noise here: 31 rounds of edits to another method's global stage (cuts, rerank sizes, floors,
  staged unfreezing) were never deeper than the same code on new topologies.
- Fidelity: the 10-frequency grid costs about 0.2 of a full row and ranks well at screening depth, but at deep
  endpoints only loosely (gradient cosine 0.73-0.83); 25 frequencies track closely (0.97-0.98). Each extra grid costs
  its own compile (about 100 s) inside the budget.
"""

MOVES = f"""
## What to change: the FAMILY choice of the racing (and, if you like, a learned prior)
- Family diversity: make the hand-over cover several distinct routing families (which arms carry the megawatts, which
  series pairs, which readout circulator) instead of near-copies of one. Lock patterns (tunings on a multiple of
  180 deg), donor topologies and power-carrying parameters tell families apart.
- Routing moves: re-lock subsets of tunings (ctx.resonate with signs), recombine one donor's lock pattern with
  another's parameters, choose donors whose bright arms map onto different cells of this topology.
- Power-efficiency scoring: prefer families deep AT the limit (loss per bright component, few components at 3.5 MW).
  ctx.donor_diag[i] (aligned with ctx.library[i]; None if unknown) is donor i's power structure ON ITS OWN topology
  (reference simulator, official limits), columns ctx.diag_cols = {frame.DIAG_COLS}: feasible, components at the 3.5
  MW limit, max hard-side MW, components above 1 MW, components at the 2 kW soft-side limit, legs above 3 MW, legs above
  1 MW, series pairs of legs above 3 MW through a directional beamsplitter, lock fraction. ctx.library[i]["loss"] is
  the donor's own loss. After a transplant the routing on this target can differ.
- Learned priors: you may define `prepare(train)`. It runs once per run BEFORE the clock (limit 600 s of wall time on
  the same A100, recorded as offline cost; over the limit or an exception = no value). `train` is a list of
  {{"topology", "kv", "loss", "kind" ("lib"|"run"), "rotation"}}: lib-v5 and the best design of every run since
  November, with quarter turns, loss <= 0.3, no Round 4, holdout or development topology (so never this target).
  Its return value is ctx.prepared inside search, e.g. a generative model (flow matching, a mixture over lock
  patterns, a density over key roles via ctx.roles) to sample starts or proposals in-run. Keys differ across
  topologies; ctx.transplant(entry) maps a design onto this topology. jax is available.
- Not a valid proposal by itself: retuning constants (step sizes, rung lengths, cut sizes, switch times) of an
  existing racing. Keep the time split unless your family mechanism needs another.
"""

ANSWER = """## Answer format
TITLE: <one line>
MECHANISM: <2-5 sentences: which family choice (or learned prior) your racing makes and why it should commit to a
deeper family at 3.5 MW, also on new topologies>
then exactly one ```python block with the complete module (imports, helpers, search(ctx), optional prepare(train))."""


def interface():
    s = S["Interface: write ONE Python module"].rstrip().split("Example (a baseline")[0].rstrip()
    a, b = s.index("`train` is a list"), s.index("`ctx`:")
    s = s[:a] + "`train` is HX5's training set (see above). " + s[b:]
    assert "lib-v4" not in s
    return s + ("\n- HX5 extras: ctx.donor_diag, ctx.diag_cols, ctx.prepared (prepare's return value or None). "
                "ctx.budget, ctx.remaining() refer to the racing phase (it ends at 0.40 of the run's budget).")


def task_text(controls=""):
    parts = [S["head"], PROBLEM, METHOD.strip("\n"), SCORE.strip("\n"), EVIDENCE.strip("\n"), MOVES.strip("\n"),
             "## BASE: global40's racing module (steered-r14), verbatim\n```python\n" + frame.base_code().rstrip()
             + "\n```", S["Related work"].rstrip(), interface(), ANSWER]
    if controls:
        parts.append(f"## Controls (same code scored against itself)\n{controls}")
    return "\n\n".join(parts) + "\n"


STEP = {
    "draft": "\nThis step: DRAFT a new racing module, a family-choice mechanism (or learned prior) that differs from "
             "every draft already in the tree. BASE is the reference.",
    "improve": "\nThis step: IMPROVE node {nid} (the incumbent: {why}). Keep what works, change its family choice. "
               "Its code:\n```python\n{code}\n```",
    "debug": "\nThis step: DEBUG node {nid}. It produced no score (failures below). Fix the cause and keep its idea; "
             "if the idea itself cannot work within the budget, make the smallest change that makes it run. Its code:"
             "\n```python\n{code}\n```\nIts failures:\n{fail}",
}
NOTES_SYSTEM = "You keep a research journal for an automated method search. Be factual, specific and brief."
NOTES = """A search method was proposed and run. Write the journal entry: 2-4 sentences on what it did, what happened
(scores against noise, failures, timing, hand-over), and one concrete lesson for later steps. No preamble.

Node {nid} ({action}, parent {parent}): {title}
Mechanism: {mech}
Result: {result}
Per-run feedback:
{feedback}"""
