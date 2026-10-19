"""Learn2Design 2026 submission (team s_boehler).

Independent implementation written from our own behavioral specification (Oct 2026).
Approach: library of our own deep endpoint designs (exact C4 rotations), audition
with successive halving, prior-weighted admission, two-deme multi-start Adam with
within-deme selection and donor kicks. The transplant-based multi-start idea was
inspired by public competition entries (see our technical report).

Pipeline per topology (all evaluations go through the documented Objective API):

1. Before logging: load the endpoint library, warm up the batched aux paths.
2. After ``start_logging``: draw 16 uniform starts, screen a jittered pool of 1024
   value-only evaluations around them and keep 16 diverse "natives".
3. Transplant every library endpoint outside the target's C4 orbit, cap to 203 by
   prior, audition natives + library with successive-halving Adam (90 steps).
4. Admit 16 chains (prior-shifted rank walk, per-topology cap 2, merit fill).
5. Two demes of 8 Adam chains until the budget ends; within-deme selection at
   progress 0.5 / 0.8 with extrapolated scores; donor kicks (deme A on stagnation,
   deme B on schedule) that transplant diverse library donors into the worst 3.
6. Commit (S2f): from progress 0.33 (rechecked until 0.6) once any chain is locked
   (feasible, loss < 0), restart the 2 best distinct lineages from their best points with
   fresh Adam moments (batch 2); from 0.75 the leader and a clone of it (batch 2): the leader
   keeps the LR schedule, the clone anneals linearly to TAIL_LR_END at progress 1 (S2fT).
   Selection and kicks stop.
"""
from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path

import jax

jax.config.update("jax_enable_x64", True)  # all numerics in float64 (before dfbench)

import jax.numpy as jnp  # noqa: E402
import numpy as np  # noqa: E402
from dfbench import AlgorithmType, OptimizationAlgorithm  # noqa: E402

LIBRARY_PATH = Path(__file__).resolve().parent / "assets" / "endpoint_library.json"

# ----------------------------------------------------------------------------
# Constants
# ----------------------------------------------------------------------------
N_CHAINS = 16
GRAD_CHUNK_PROBE = (8, 16, 12, 6, 4, 2, 1)  # first size whose warmup succeeds
VALUE_CHUNK = 32
VALUE_CHUNK_FALLBACK = 8
SCREEN_BASE = 16  # uniform starts
SCREEN_SIGMAS = (0.15, 0.4, 0.9)
SCREEN_ROWS_PER_SIGMA = 336  # pool = 16 + 3 * 336 = 1024
SHORTLIST = 64
DONOR_LOSS_WEIGHT = 0.5
DONOR_LOSS_FLOOR = -1.0
LIBRARY_CAP = 203
DEFAULT_PRIOR = 0.2
AUDITION_RUNGS = ((512, 20), (96, 30), (32, 40))  # (alive target, steps)
AUDITION_CAP_S = 1800.0
ADAM_B1 = 0.9
ADAM_B2 = 0.99
ADAM_EPS = 1e-8
GRAD_CLIP = 1.0
GRAD_CLIP_EPS = 1e-12
LR = 0.2
LR_FINAL_FRACTION = 0.1
MERIT_OFFSET = 1000.0
IMPROVE_TOL = 1e-6
PRIOR_WEIGHT = 3.0
PRIOR_CLIP = (0.001, 0.999)
PER_TOPOLOGY_CAP = 2
DEME_SIZE = 8
SELECTION_POINTS = (0.5, 0.8)
SELECTION_KEEP = 0.5
CLONE_NOISE = 0.05
HISTORY_EVERY = 20
HISTORY_WINDOW_NUM, HISTORY_WINDOW_DEN = 2, 5  # window = floor(2 |H| / 5)
HISTORY_WINDOW_MIN = 4
HISTORY_MIN_POINTS = 5
HISTORY_LAG = 0.02
EXTRAPOLATION_STOP = 0.97
CREDIT_CAP = 1.0
SLOPE_DENOM_FLOOR = 1e-9
KICK_PATIENCE = 0.05
KICK_MIN_PROG = 0.03
KICK_MAX_PROG = 0.6
KICK_FRACTION = 0.34  # of a deme of 8 -> 3 chains
KICK_POOL = 64
KICK_NOISE = 0.7
DEME_B_SCHEDULE = (0.32, 0.52)
KICK_PROTECTION = 0.1
RESCUE_NOISE = 0.1
LOGIT_CLIP = 1e-12
LOG_EVERY = 50
COMMIT_CHECKS = (0.33, 0.38, 0.43, 0.48, 0.53, 0.58)  # progress points that may trigger the commit
COMMIT_ROWS = 2
LINEAGE_MIN_U = 0.05  # RMS distance in u below which two best points are one lineage
SOLO_PROG = 0.75
TAIL_LR_END = 0.002  # the annealing clone's LR at progress 1.0

# C4 symmetry of the 5x5 UIFO index grid (clockwise quarter turn).
_BOUNDARY = ("01", "02", "03", "10", "14", "20", "24", "30", "34", "41", "42", "43")
_INTERIOR = tuple(f"{x}{y}" for x in "123" for y in "123")
_TURN_ORIENT = {"A": "C", "C": "B", "B": "D", "D": "A", "E": "G", "G": "F", "F": "H", "H": "E"}


# ----------------------------------------------------------------------------
# Pure helpers: keys, mappings, transplant, symmetry
# ----------------------------------------------------------------------------
def pair_key(pair) -> str:
    return f"{repr(pair[0])}|{repr(pair[1])}"


def property_token(key: str) -> str:
    return key.split("|", 1)[1].strip("'")


def sigmoid(z):
    e = np.exp(-np.abs(np.asarray(z, dtype=np.float64)))
    return np.where(np.asarray(z) >= 0, 1.0 / (1.0 + e), e / (1.0 + e))


def logit_clip(u):
    u = np.clip(np.asarray(u, dtype=np.float64), LOGIT_CLIP, 1.0 - LOGIT_CLIP)
    return np.log(u / (1.0 - u))


def _inverse_unit_mapping(u):
    """Objective inverse mapping: clipped logit (tighter than the library default)."""
    u = jnp.clip(u, LOGIT_CLIP, 1.0 - LOGIT_CLIP)
    return jnp.log(u / (1.0 - u))


def bounded_to_z(x, lb, ub):
    return logit_clip((np.asarray(x, dtype=np.float64) - lb) / (ub - lb))


def merit(loss, feasible, penalty):
    loss = np.asarray(loss, dtype=np.float64)
    out = np.where(np.asarray(feasible, dtype=bool), loss, MERIT_OFFSET + np.asarray(penalty, dtype=np.float64))
    return np.where(np.isfinite(out), out, np.inf)


def transplant(kv: dict, keys, lb, ub) -> np.ndarray:
    """Donor {pair_key: bounded value} -> bounded vector in target key order."""
    by_token: dict[str, list[float]] = {}
    for key, value in kv.items():
        by_token.setdefault(property_token(key), []).append(float(value))
    x = np.empty(len(keys), dtype=np.float64)
    for i, key in enumerate(keys):
        if key in kv:
            x[i] = float(kv[key])
        elif by_token.get(property_token(key)):
            x[i] = float(np.median(by_token[property_token(key)]))
        else:
            x[i] = 0.5 * (lb[i] + ub[i])
    return np.clip(x, lb, ub)


def turn_topology(topology: str) -> str:
    """Clockwise quarter turn of a 3x3 UIFO topology string."""
    interior, boundary = topology.split("-")
    if len(interior) != len(_INTERIOR) or len(boundary) != len(_BOUNDARY):
        raise ValueError(f"unsupported topology {topology!r}")

    def turn(xy):
        return f"{xy[1]}{4 - int(xy[0])}"

    cells = {turn(p): _TURN_ORIENT[c] for p, c in zip(_INTERIOR, interior)}
    ports = {turn(p): t for p, t in zip(_BOUNDARY, boundary)}
    return "".join(cells[p] for p in _INTERIOR) + "-" + "".join(ports[p] for p in _BOUNDARY)


def own_orbit(topology: str) -> set:
    orbit, cur = {topology}, topology
    for _ in range(3):
        try:
            cur = turn_topology(cur)
        except Exception:  # not a 3x3 topology: the orbit is the topology itself
            break
        orbit.add(cur)
    return orbit


def hamming(a: str, b: str) -> int:
    return sum(ca != cb for ca, cb in zip(a, b))


def rank_donors(topologies, losses, target: str) -> list:
    """Same-length donors ordered by Hamming + 0.5 max(loss, -1), then Hamming, then
    input order."""
    rows = []
    for i, (t, loss) in enumerate(zip(topologies, losses)):
        if len(t) != len(target):
            continue
        d = hamming(t, target)
        rows.append((d + DONOR_LOSS_WEIGHT * max(float(loss), DONOR_LOSS_FLOOR), d, i))
    rows.sort()
    return [r[2] for r in rows]


def load_library(path) -> list:
    entries = json.loads(Path(path).read_text())["entries"]
    return [dict(topology=str(e["topology"]), kv=dict(e["kv"]), loss=float(e["loss"]),
                 prior=float(e.get("lock_prior", DEFAULT_PRIOR))) for e in entries]


# ----------------------------------------------------------------------------
# Initialization helpers
# ----------------------------------------------------------------------------
def build_screen_pool(base, rng, sigmas, rows_per_sigma) -> np.ndarray:
    rows = [base]
    for sigma in sigmas:
        pick = rng.integers(0, len(base), size=rows_per_sigma)
        rows.append(base[pick] + sigma * rng.standard_normal((rows_per_sigma, base.shape[1])))
    return np.concatenate(rows, axis=0)


def diversity_pick(z, merits, scale, shortlist: int, k: int) -> list:
    """Best of the shortlist, then greedy max-min distance of (z_a - z_b)/scale."""
    cand = np.argsort(merits, kind="stable")[:shortlist]
    chosen = [int(cand[0])]
    mind = np.linalg.norm((z[cand] - z[cand[0]]) / scale, axis=1)
    taken = np.zeros(len(cand), dtype=bool)
    taken[0] = True
    while len(chosen) < min(k, len(cand)):
        j = int(np.argmax(np.where(taken, -np.inf, mind)))
        taken[j] = True
        chosen.append(int(cand[j]))
        mind = np.minimum(mind, np.linalg.norm((z[cand] - z[cand[j]]) / scale, axis=1))
    return chosen


def library_cap_order(priors, merits, cap: int) -> np.ndarray:
    """Indices ordered by prior descending, merit ascending, then input order."""
    idx = np.arange(len(priors))
    return np.lexsort((idx, np.asarray(merits), -np.asarray(priors)))[:cap]


def sanitize_grad(g) -> np.ndarray:
    g = np.where(np.isfinite(g), g, 0.0)
    norm = np.linalg.norm(g, axis=1, keepdims=True)
    return g * np.minimum(1.0, GRAD_CLIP / (norm + GRAD_CLIP_EPS))


def adam_direction(m, v, g, t: int):
    m = ADAM_B1 * m + (1.0 - ADAM_B1) * g
    v = ADAM_B2 * v + (1.0 - ADAM_B2) * g * g
    m_hat = m / (1.0 - ADAM_B1 ** t)
    v_hat = v / (1.0 - ADAM_B2 ** t)
    return m, v, m_hat / (np.sqrt(v_hat) + ADAM_EPS)


def audition_lr(s: int, total: int) -> float:
    return LR * (LR_FINAL_FRACTION + (1.0 - LR_FINAL_FRACTION) * (1.0 - s / total))


def main_lr(prog: float) -> float:
    return LR * (LR_FINAL_FRACTION + (1.0 - LR_FINAL_FRACTION) * (1.0 - min(max(prog, 0.0), 1.0)))


def tail_lr(prog: float) -> float:
    """Clone LR: linear from main_lr(SOLO_PROG) at SOLO_PROG to TAIL_LR_END at progress 1."""
    s = min(max((prog - SOLO_PROG) / (1.0 - SOLO_PROG), 0.0), 1.0)
    return main_lr(SOLO_PROG) + (TAIL_LR_END - main_lr(SOLO_PROG)) * s


def cut_alive(alive, best, n_natives: int, target: int) -> np.ndarray:
    """Natives stay; keep the (target - n_natives) alive non-natives with lowest best."""
    others = np.flatnonzero(alive[n_natives:]) + n_natives
    keep = others[np.argsort(best[others], kind="stable")[:max(target - n_natives, 0)]]
    out = np.zeros_like(alive)
    out[:n_natives] = alive[:n_natives]
    out[keep] = True
    return out


def run_audition(z0, n_natives: int, grad_eval, should_stop, rungs) -> dict:
    """Successive-halving Adam audition. grad_eval(Z) -> (merits, grads)."""
    z = np.array(z0, dtype=np.float64)
    m, v = np.zeros_like(z), np.zeros_like(z)
    best, best_z = np.full(len(z), np.inf), z.copy()
    alive = np.ones(len(z), dtype=bool)
    total, s, completed, sizes = sum(steps for _, steps in rungs), 0, 0, []
    for r, (target, steps) in enumerate(rungs):
        if r > 0:
            alive = cut_alive(alive, best, n_natives, target)
        sizes.append(int(alive.sum()))
        ran = 0
        for _ in range(steps):
            if should_stop():
                break
            idx = np.flatnonzero(alive)
            merits, grads = grad_eval(z[idx])
            better = merits < best[idx]
            best[idx[better]] = merits[better]
            best_z[idx[better]] = z[idx[better]]
            s += 1
            m[idx], v[idx], step = adam_direction(m[idx], v[idx], sanitize_grad(grads), s)
            z[idx] -= audition_lr(s, total) * step
            ran += 1
        if ran < steps:
            break
        completed += 1
    return dict(best=best, best_z=best_z, alive=alive, completed=completed, steps=s, sizes=sizes)


def admission_walk_order(merits, priors):
    """Library walk order by rank - 3 logit(prior) (shift 0 for infeasible merit)."""
    merits = np.asarray(merits, dtype=np.float64)
    rank = np.empty(len(merits))
    rank[np.argsort(merits, kind="stable")] = np.arange(len(merits))
    p = np.clip(np.asarray(priors, dtype=np.float64), *PRIOR_CLIP)
    shift = np.where(merits < MERIT_OFFSET, np.log(p / (1.0 - p)), 0.0)
    score = rank - PRIOR_WEIGHT * shift
    return np.lexsort((rank, score)), score


def admit(best, priors, topologies, is_library, alive, slots: int) -> list:
    """Pool indices of the admitted chains, sorted by best merit ascending."""
    lib = [i for i in range(len(best)) if is_library[i] and np.isfinite(best[i])]
    order, _ = admission_walk_order([best[i] for i in lib], [priors[i] for i in lib])
    admitted, per_topology = [], Counter()
    for j in order:
        if len(admitted) >= slots:
            break
        i = lib[j]
        if per_topology[topologies[i]] >= PER_TOPOLOGY_CAP:
            continue
        admitted.append(i)
        per_topology[topologies[i]] += 1
    if len(admitted) < slots:  # small library: fill from the alive pool by merit
        rest = sorted((i for i in np.flatnonzero(alive) if i not in admitted), key=lambda i: (best[i], i))
        admitted += [int(i) for i in rest[:slots - len(admitted)]]
    return sorted(admitted, key=lambda i: best[i])


# ----------------------------------------------------------------------------
# Main-loop helpers
# ----------------------------------------------------------------------------
def extrapolated_scores(history, cur, prog: float) -> np.ndarray:
    """Best merit extrapolated along the median log-progress slope of recent history."""
    cur = np.asarray(cur, dtype=np.float64)
    eligible = [(p, b) for p, b in history if p < prog - HISTORY_LAG]
    if len(eligible) < HISTORY_MIN_POINTS or prog >= EXTRAPOLATION_STOP:
        return cur.copy()
    window = eligible[-max(HISTORY_WINDOW_MIN, HISTORY_WINDOW_NUM * len(eligible) // HISTORY_WINDOW_DEN):]
    with np.errstate(all="ignore"):
        dlog = np.diff(np.log([p for p, _ in window]))
        dlog = np.where(np.abs(dlog) < SLOPE_DENOM_FLOOR, SLOPE_DENOM_FLOOR, dlog)
        slopes = np.diff(np.stack([b for _, b in window]), axis=0) / dlog[:, None]
        slope = np.minimum(np.median(slopes, axis=0), 0.0)
        score = np.maximum(cur - slope * math.log(prog), cur - CREDIT_CAP)
    keep = ~np.isfinite(cur) | (cur >= MERIT_OFFSET)
    score[keep] = cur[keep]
    return score


def commit_rows(best, best_z, k: int, min_u: float) -> list:
    """Up to k locked rows (merit < 0) by best merit, each at RMS u-distance >= min_u
    from the rows already kept."""
    u = sigmoid(best_z)
    keep = []
    for i in np.argsort(best, kind="stable"):
        if len(keep) == k or not best[i] < 0.0:
            break
        if all(np.sqrt(np.mean((u[i] - u[j]) ** 2)) >= min_u for j in keep):
            keep.append(int(i))
    return keep


def selection_pairs(scores, demes, last_kick, prog: float) -> list:
    """(loser, elite) replacements within each deme; recently kicked losers protected."""
    pairs = []
    for deme in demes:
        s = np.asarray(scores, dtype=np.float64)[deme]
        order = np.asarray(deme)[np.lexsort((np.arange(len(deme)), np.nan_to_num(s, nan=np.inf), np.isnan(s)))]
        n_keep = int(round(SELECTION_KEEP * len(deme)))
        elites = order[:n_keep]
        losers = [int(c) for c in order[n_keep:] if prog - last_kick[c] >= KICK_PROTECTION]
        pairs += [(loser, int(elites[i])) for i, loser in enumerate(losers)]
    return pairs


def apply_selection(z, best_z, pairs, rng):
    """Clone elite best points (+ noise) into losers in place; return zeroed moments
    for all chains. Stored best merits / points are left untouched."""
    for loser, elite in pairs:
        z[loser] = best_z[elite] + CLONE_NOISE * rng.standard_normal(z.shape[1])
    return np.zeros_like(z), np.zeros_like(z)


def deme_a_fires(state: dict, deme_min: float, prog: float) -> bool:
    if deme_min < state["best"] - IMPROVE_TOL:
        state["best"], state["last_improve"] = deme_min, prog
        return False
    if prog - state["last_improve"] >= KICK_PATIENCE and KICK_MIN_PROG < prog <= KICK_MAX_PROG:
        state["last_improve"] = prog
        return True
    return False


def deme_b_fires(state: dict, prog: float) -> bool:
    due = [p for p in state["pending"] if p <= prog]
    state["pending"] = [p for p in state["pending"] if p > prog]
    return bool(due) and prog <= KICK_MAX_PROG


def kicked_chains(best, deme, n_kick: int) -> list:
    order = np.asarray(deme)[np.argsort(np.asarray(best)[deme], kind="stable")]
    return [int(c) for c in order[-n_kick:]]


def assign_kick_donors(pool_u, ref_u, n: int) -> list:
    """Greedy max-min u-distance donor choice; None once the pool is exhausted."""
    used = np.zeros(len(pool_u), dtype=bool)
    ref = np.asarray(ref_u, dtype=np.float64)
    picks = []
    for _ in range(n):
        if used.all():  # library with fewer than n usable donors
            picks.append(None)
            continue
        dist = np.min(np.linalg.norm(pool_u[:, None, :] - ref[None], axis=2), axis=1)
        j = int(np.argmax(np.where(used, -np.inf, dist)))
        used[j] = True
        picks.append(j)
        ref = np.vstack([ref, pool_u[j]])
    return picks


# ----------------------------------------------------------------------------
# Algorithm
# ----------------------------------------------------------------------------
class LC16Cleanroom(OptimizationAlgorithm):
    algorithm_str = "lc16_cleanroom"
    algorithm_type = AlgorithmType.GRADIENT_BASED

    def __init__(self):
        self.phase_log = []  # diagnostic phase lines of the latest optimize call

    def _log(self, msg: str) -> None:
        self.phase_log.append(msg)
        print(f"[lc16] {msg}", flush=True)

    # -- lifecycle -----------------------------------------------------------
    def optimize(self, objective, init_params=None, random_seed=None, **kwargs):
        if kwargs:
            raise TypeError(f"unexpected keyword arguments: {sorted(kwargs)}")
        seed = 0 if random_seed is None else int(random_seed)
        self.phase_log.clear()
        self.prepare(objective, unbounded=True, random_seed=seed)
        objective.set_space_mode(True, unit_mapping=jax.nn.sigmoid, inverse_unit_mapping=_inverse_unit_mapping)
        self.obj, self.rng = objective, np.random.default_rng(seed)
        self.notes, self.best_feasible = [], np.inf
        library = self._open_library()
        self._warmup()

        objective.start_logging()
        target = str(objective.problem_spec["params"]["topology"])
        self.keys = [pair_key(p) for p in objective.optimization_pairs]
        bounds = np.asarray(objective.bounds, dtype=np.float64)
        self.lb, self.ub = bounds[0], bounds[1]
        self.n = len(self.keys)
        orbit = own_orbit(target)
        self.kick_pool = self._kick_pool(library, target, orbit)

        natives = self._screen(self._uniform_z(SCREEN_BASE))
        z0, merits0 = self._initialize_chains(natives, library, orbit)
        self._main_loop(z0, merits0)

        failures = [msg for kind, msg in self.notes if kind == "failure"]
        if failures:
            raise RuntimeError("fail-closed: " + "; ".join(failures))
        return None

    def _note(self, kind: str, msg: str) -> None:
        self.notes.append((kind, msg))
        self._log(f"{kind}: {msg}")

    def _open_library(self):
        try:
            return load_library(LIBRARY_PATH)
        except Exception as exc:
            self._note("failure", f"endpoint library load failed: {exc!r}")
            return []

    def _warmup(self) -> None:
        obj, self.cs = self.obj, None
        for c in GRAD_CHUNK_PROBE:
            try:
                obj.warmup_vmap_value_and_grad_aux(batch_size=c)
            except Exception:
                continue
            self.cs = c
            break
        if self.cs is None:
            raise RuntimeError("no batched value_and_grad_aux size could be warmed up")
        for extra in ({N_CHAINS % self.cs, (N_CHAINS + LIBRARY_CAP) % self.cs} | {1, COMMIT_ROWS}) - {0}:
            try:  # timing only: trailing chunks of the main loop / audition, committed batches
                obj.warmup_vmap_value_and_grad_aux(batch_size=extra)
            except Exception:
                pass
        self.vs = VALUE_CHUNK
        try:
            obj.warmup_vmap_value_aux(batch_size=VALUE_CHUNK)
        except Exception as exc:
            self.vs = VALUE_CHUNK_FALLBACK
            obj.warmup_vmap_value_aux(batch_size=self.vs)
            self._note("exempt", f"value warmup at {VALUE_CHUNK} failed ({exc!r}); chunk {self.vs}")
        self._log(f"warmup done: grad chunk {self.cs}, value chunk {self.vs}")

    # -- evaluation ----------------------------------------------------------
    def _track(self, loss, feas) -> None:
        ok = feas & np.isfinite(loss)
        if ok.any():
            self.best_feasible = min(self.best_feasible, float(loss[ok].min()))

    def _grad_eval(self, z):
        parts = []
        for start in range(0, len(z), self.cs):
            loss, grad, aux = self.obj.vmap_value_and_grad_aux(jnp.asarray(z[start:start + self.cs]))
            parts.append((loss, grad, aux["is_feasible"], aux["penalty"]))
        loss, grad, feas, pen = (np.concatenate([np.asarray(p[i]) for p in parts]) for i in range(4))
        feas = feas.astype(bool)
        self._track(loss, feas)
        return loss.astype(np.float64), merit(loss, feas, pen), grad.astype(np.float64)

    def _value_eval(self, z):
        parts = []
        for start in range(0, len(z), self.vs):
            loss, aux = self.obj.vmap_value_aux(jnp.asarray(z[start:start + self.vs]))
            parts.append((loss, aux["is_feasible"], aux["penalty"]))
        loss, feas, pen = (np.concatenate([np.asarray(p[i]) for p in parts]) for i in range(3))
        feas = feas.astype(bool)
        self._track(loss, feas)
        return merit(loss, feas, pen)

    def _uniform_z(self, rows: int):
        return logit_clip(self.rng.random((rows, self.n)))

    # -- initialization ------------------------------------------------------
    def _screen(self, base):
        pool = build_screen_pool(base, self.rng, SCREEN_SIGMAS, SCREEN_ROWS_PER_SIGMA)
        merits = self._value_eval(pool)
        pick = diversity_pick(pool, merits, self.ub - self.lb, SHORTLIST, N_CHAINS)
        self._log(f"screen: pool {len(pool)}, best merit {merits.min():.4f}, "
                  f"natives {np.round(merits[pick], 3).tolist()}")
        return pool[pick]

    def _initialize_chains(self, natives, library, orbit):
        t0 = self.obj.time_elapsed
        lib = [e for e in library if e["topology"] not in orbit]
        if not lib:
            self._note("info", "no library candidates; natives go straight to the main loop")
            return natives, np.full(N_CHAINS, np.inf)
        z_lib = np.array([bounded_to_z(transplant(e["kv"], self.keys, self.lb, self.ub), self.lb, self.ub)
                          for e in lib])
        if len(lib) > LIBRARY_CAP:
            keep = library_cap_order([e["prior"] for e in lib], self._value_eval(z_lib), LIBRARY_CAP)
            lib, z_lib = [lib[i] for i in keep], z_lib[keep]
        n_nat = len(natives)
        pool = np.concatenate([natives, z_lib])
        priors = [None] * n_nat + [e["prior"] for e in lib]
        topologies = [None] * n_nat + [e["topology"] for e in lib]
        is_library = [False] * n_nat + [True] * len(lib)

        def should_stop():
            return self.obj.budget_exceeded or self.obj.time_elapsed - t0 > AUDITION_CAP_S

        aud = run_audition(pool, n_nat, lambda z: self._grad_eval(z)[1:], should_stop, AUDITION_RUNGS)
        seconds = self.obj.time_elapsed - t0
        if aud["completed"] == 0:
            self._note("info", f"audition completed no rung ({aud['steps']} steps, {seconds:.0f}s); natives kept")
            return natives, aud["best"][:n_nat]
        chosen = admit(aud["best"], priors, topologies, is_library, aud["alive"], N_CHAINS)
        from_lib = [i for i in chosen if is_library[i]]
        self._log(f"admission: {len(from_lib)} from library, rungs {aud['completed']}, steps {aud['steps']}, "
                  f"alive sizes {aud['sizes']}, {seconds:.0f}s, best merit {aud['best'][chosen[0]]:.4f}")
        for i in from_lib:
            self._log(f"  admitted {topologies[i]} merit {aud['best'][i]:.4f} prior {priors[i]:.3f}")
        return aud["best_z"][chosen], aud["best"][chosen]

    def _kick_pool(self, library, target, orbit):
        """Bounded-u vectors of the 64 nearest library donors outside the orbit."""
        lib = [e for e in library if e["topology"] not in orbit]
        order = rank_donors([e["topology"] for e in lib], [e["loss"] for e in lib], target)
        rows = [transplant(lib[i]["kv"], self.keys, self.lb, self.ub) for i in order[:KICK_POOL]]
        return (np.array(rows) - self.lb) / (self.ub - self.lb) if rows else np.zeros((0, self.n))

    # -- main loop -----------------------------------------------------------
    def _main_loop(self, z, audition_merits):
        obj, rng = self.obj, self.rng
        z = np.array(z, dtype=np.float64)
        m, v = np.zeros_like(z), np.zeros_like(z)
        best, best_z = np.full(N_CHAINS, np.inf), z.copy()
        last_kick = np.full(N_CHAINS, -1e9)
        demes = [np.arange(DEME_SIZE), np.arange(DEME_SIZE, 2 * DEME_SIZE)]
        n_kick = int(round(KICK_FRACTION * DEME_SIZE))
        kicks_on = len(self.kick_pool) > 0
        state_a = dict(best=np.inf, last_improve=0.0)
        state_b = dict(pending=list(DEME_B_SCHEDULE))
        selections, history, k = list(SELECTION_POINTS), [], 0
        commit_checks, committed, t0, forked = list(COMMIT_CHECKS), False, 0, False
        while not obj.budget_exceeded:
            k += 1
            loss, merits, grads = self._grad_eval(z)
            if k == 1:
                feas = int(np.sum(merits < MERIT_OFFSET))
                self._log(f"main start: merit min {merits.min():.4f} p25 {np.percentile(merits, 25):.4f} "
                          f"median {np.median(merits):.4f}, feasible {feas}/{N_CHAINS}")
                self._log(f"demes: A = slots 0-7 (audition merits "
                          f"{np.round(audition_merits[:DEME_SIZE], 3).tolist()}), B = slots 8-15")
            better = merits < best
            best[better], best_z[better] = merits[better], z[better]
            m, v, step = adam_direction(m, v, sanitize_grad(grads), k - t0)
            prog = obj.budget_progress_fraction
            if k % HISTORY_EVERY == 0:
                history.append((prog, best.copy()))
            lr = main_lr(prog)
            lrs = np.array([lr, tail_lr(prog)]) if forked else np.full(len(z), lr)
            z = z - lrs[:, None] * step
            self._rescue(z, loss, best, best_z)
            due = [p for p in selections if prog >= p]
            if due:
                selections = [p for p in selections if p not in due]
                scores = extrapolated_scores(history, best, prog)
                m, v = apply_selection(z, best_z, selection_pairs(scores, demes, last_kick, prog), rng)
                lead = int(np.argmin(np.where(np.isnan(scores), np.inf, scores)))
                self._log(f"selection prog {prog:.3f} step {k}: lead best {best[lead]:.4f}, "
                          f"median best {np.median(best):.4f}")
            if kicks_on:
                fire_a = deme_a_fires(state_a, float(best[demes[0]].min()), prog)
                fire_b = deme_b_fires(state_b, prog)
                for deme, fire in zip(demes, (fire_a, fire_b)):
                    if fire:
                        self._kick(deme, n_kick, z, m, v, best, last_kick, prog, k)
            due = [p for p in commit_checks if prog >= p]
            if due:
                commit_checks = [p for p in commit_checks if p not in due]
                rows = commit_rows(best, best_z, COMMIT_ROWS, LINEAGE_MIN_U)
                if rows:
                    z, best, best_z = best_z[rows].copy(), best[rows], best_z[rows]
                    m, v, t0 = np.zeros_like(z), np.zeros_like(z), k
                    selections, commit_checks, kicks_on, committed = [], [], False, True
                self._log(f"commit check prog {prog:.3f} step {k}: rows {rows} best "
                          f"{np.round(best, 4).tolist() if rows else 'none locked'}")
            if committed and not forked and prog >= SOLO_PROG:
                lead, forked = int(np.argmin(best)), True
                z, m, v, best, best_z = (x[[lead, lead]] for x in (z, m, v, best, best_z))
                self._log(f"solo prog {prog:.3f} step {k}: row {lead} best {best[0]:.4f} + annealing clone")
            if k % LOG_EVERY == 0:
                self._log(f"step {k} prog {prog:.3f} best {best.min():.4f} median {np.median(best):.4f} "
                          f"lr {lr:.4f} best feasible {self.best_feasible:.4f}")
        self._log(f"done: {k} main steps, best feasible {self.best_feasible:.4f}, rows {np.round(best, 4).tolist()}")

    def _rescue(self, z, loss, best, best_z) -> None:
        broken = ~np.isfinite(z).all(axis=1) | ~np.isfinite(loss)
        for c in np.flatnonzero(broken):
            if np.isfinite(best[c]):
                z[c] = best_z[c] + RESCUE_NOISE * self.rng.standard_normal(self.n)
            else:
                z[c] = self._uniform_z(1)[0]

    def _kick(self, deme, n_kick, z, m, v, best, last_kick, prog, k) -> None:
        kicked = kicked_chains(best, deme, n_kick)
        ref = sigmoid(np.delete(z, kicked, axis=0))
        picks = assign_kick_donors(self.kick_pool, ref, len(kicked))
        for c, j in zip(kicked, picks):
            if j is not None:
                z[c] = logit_clip(self.kick_pool[j]) + KICK_NOISE * self.rng.standard_normal(self.n)
            m[c], v[c], best[c], last_kick[c] = 0.0, 0.0, np.inf, prog
        self._log(f"kick step {k} prog {prog:.3f}: {len(kicked)} chains {kicked}, "
                  f"global best merit {np.min(best):.4f}, best feasible {self.best_feasible:.4f}")
