# Clean-room behavioral spec: LC16 optimizer (library audition + two-deme Adam)

Scope: behavior of the competition package `malLC16-prior-rot` under its baked
configuration only. Written from the source as a behavioral description; the
implementer must not consult that source. Allowed inputs: this spec, the dfbench
docs (`docs/dfbench_overview.md`, `docs/submission.md`), the installed `dfbench`,
`lab/structgen/symmetry.py` (`turn_topology`) and `lab/structgen/library.py`
(`pair_key`), plus the three asset files described in section 3.
Bit-exact reproduction of random streams is NOT required; determinism given the
seed is. Every simplification relative to the source is marked **[S#]** and argued.

## 0. Glossary and notation

- B = 16 chains. n = `objective.n_params`. "z" = unbounded vector, "u" = normalized
  position in [0,1]^n, "x" = bounded physical vector, x = lb + (ub − lb)·u.
- prog = `objective.budget_progress_fraction` (0 → 1 over the 4-hour wall clock).
- merit(loss, feasible, penalty) = loss if feasible, else 1000 + penalty; any
  non-finite merit becomes +inf. Lower is better everywhere.
- "best feasible" = running minimum of finite losses with `is_feasible` true, over
  every evaluation the algorithm makes (diagnostic only; scoring is done by the
  Objective's own log).

## 1. Objective usage and lifecycle

1. At module import, enable JAX 64-bit mode before importing dfbench (all numerics
   are float64).
2. `optimize(objective, init_params=None, random_seed=None, **kwargs)`:
   reject any extra keyword argument (raise). `init_params` is ignored. All
   algorithm state is fresh on every call (one instance may serve many topologies).
   Seed = `random_seed`, or 0 when None. Call the base-class `prepare(objective,
   unbounded=True, random_seed=random_seed)`.
3. Space mode: `set_space_mode(True, unit_mapping=sigmoid, inverse_unit_mapping=g)`
   with g(u) = log(u'/(1 − u')), u' = clip(u, 1e-12, 1 − 1e-12) (tighter than the
   library default so bound-saturated values survive the round trip). The
   algorithm's own bounded→z conversion uses the same formula on
   u = (x − lb)/(ub − lb). Default penalty function is kept.
4. Before logging (instance-independent work only): open the dataset index
   (section 3.3), then warm up. Batched value+grad warmup: try
   `warmup_vmap_value_and_grad_aux(batch_size=c)` for c in 8, 16, 12, 6, 4, 2, 1
   (each capped at B) and keep the first that does not raise as the gradient chunk
   size cs (normally 8). If B is not a multiple of cs, also warm the remainder
   size. Value-only warmup: `warmup_vmap_value_aux(batch_size=32)`; if that raises,
   set the screen chunk to 8, warm that, and record an *exempt* failure note.
5. `start_logging()`. Only after this read the topology
   (`problem_spec["params"]["topology"]`), `optimization_pairs` and `bounds` for
   topology-dependent work.
6. Evaluation calls (always in z space):
   - gradient evals: `vmap_value_and_grad_aux` on consecutive chunks of cs rows;
     concatenate losses, gradients, `aux["is_feasible"]`, `aux["penalty"]`;
   - value-only evals: `vmap_value_aux` on chunks of the screen chunk (32), using
     the same two aux fields.
   Odd-sized trailing chunks are simply evaluated (their compile time counts
   against the budget; the implementer may additionally warm those sizes before
   logging — timing-only).
7. Time: the main loop runs while `budget_exceeded` is false. The audition
   (section 4) uses `time_elapsed` (wall seconds since `start_logging`) for its
   own 1800 s cap. No other clock is used. `optimize` returns None.
8. Fail-closed rule: keep a list of phase notes. If, after the budget ends, any
   note marks a failure (index load failure, warm-start construction failure)
   other than the exempt value-warmup fallback, raise RuntimeError listing them.

## 2. Pair keys and the bounded↔z conversions

pair key of an optimization pair p = Python `repr(p[0]) + "|" + repr(p[1])`
(identical to `lab/structgen/library.pair_key`). Examples:
`'boundary01'|'power'` (quotes included) and, for a coupled parameter,
`['mr11_ml12', 'length']|['mr21_ml22', 'length']`.
Property token of a key = the text after the first `|` with any leading/trailing
single quotes removed (`power`; for coupled keys the whole second bracket text).

## 3. Assets and transplant

### 3.1 Endpoint library (`assets/endpoint_library.json`)
Object with `entries`: a list (800 in LC16). Used fields per entry: `topology`
(22-char string), `kv` (object pair_key → bounded float), `loss` (float),
`lock_prior` (float in (0,1); default 0.2 when absent). Fields `rotation`,
`source`, `topology_seed` are not used. Rotated entries are ordinary entries whose
topology and keys are already rotated.

### 3.2 Transplant (donor kv → target bounded vector)
For each target index i with key k_i (target pair order), bounds [lb_i, ub_i]:
1. if the donor kv has k_i: value = donor value;
2. else: collect all donor values whose key has the same property token as k_i
   (including keys that also exist in the target); value = their median;
3. if no such donor value: value = (lb_i + ub_i)/2;
4. clip every value (copied or filled) to [lb_i, ub_i].
Convert to z with the clipped logit of section 1.3 when a z vector is needed.

### 3.3 Dataset donors for the native chains
`assets/dataset.h5`: structured array `entries` with fields `topology_string`
(bytes), `loss`, `param_offset`, `param_length`; flat float array
`bounded_params`. Donor parameters = `bounded_params[offset : offset+length]`.
`assets/canonical_index.npz`: `keys` (pair-key strings), `topo_list`
(topologies), `maps` (int matrix), `map_len`. For topology at row r of
`topo_list`, its pair keys in parameter order are `keys[maps[r, :map_len[r]]]`;
donor kv = zip(keys, params) truncated to the shorter. A donor missing from the
npz is a warm-start failure (does not occur for 22-char topologies).
Index: for every distinct topology string keep its lowest-loss entry (earliest
entry on ties); sort these topologies lexicographically.
Query for target t: Hamming distance d over positions for same-length strings
(other lengths excluded); score = d + 0.5·max(loss, −1). Order by score, then d,
then lexicographic topology. No own-topology exclusion here. Take the first 16
donors, transplant each (3.2) → 16 bounded starts → z. **[S1]** (source builds 96
transplants and keeps the first 16, and later builds 96 again whose result is
never used; only seconds of wall clock and the fail-closed scope differ.)
Edge: if the index cannot be opened, or transplanting raises part-way, the
missing starts are uniform draws inside the bounds, the failure is noted
(fail-closed at the end), and when the index is absent the library audition and
all kicks are skipped (screened natives go straight to the main loop).

### 3.4 Own orbit
Orbit(t) = {t and its three successive clockwise quarter turns} via
`turn_topology`; if a turn raises, stop adding turns. Library entries whose
topology lies in the orbit are never used for this target.

## 4. Initialization pipeline (after start_logging)

### 4.1 Screening (natives)
Base = the 16 dataset starts (z). Build a 1024-row pool: the 16 base rows, then
336 rows at σ = 0.15, 336 at σ = 0.4, 336 at σ = 0.9; each jitter row = a
uniformly drawn base row (with replacement) + σ·N(0, I) in z. Value-only merits
for all 1024. Shortlist the 64 lowest merits. Diversity pick of 16 from the
shortlist: start with the best-merit candidate, then repeatedly add the candidate
maximizing its minimum distance to the already-chosen set (first index on ties).
Distance quirk to replicate: Euclidean norm of (z_a − z_b)/(ub − lb) per
coordinate (z differences scaled by the bound range, not u distances). The 16
natives are kept in pick order. **[S2]** The source also collects behavior
fingerprints here for log lines only; omit.

### 4.2 Library candidates
For every library entry not in the target's orbit (library order), transplant to
the target and convert to z; record its topology and prior. If more than 203
remain: evaluate all value-only once, then keep the top 203 ordered by prior
descending, then that merit ascending, then library order. Else keep all.

### 4.3 Audition (successive halving)
Pool = 16 natives (first) + kept library candidates. Per candidate: z, two Adam
moment vectors (zero), cumulative best merit (+inf) and best point (its start).
Rungs (alive target size, steps): (512, 20), (96, 30), (32, 40); 90 steps total;
one shared step counter s across rungs.
Before rung 2 and rung 3: natives always stay alive; among alive non-natives keep
the (target − 16) with the lowest cumulative best merit (stable): 80, then 16.
Eliminated candidates freeze (they keep their best merit and best point).
Each step: if `budget_exceeded` or time_elapsed − t_audition_start > 1800 s, stop
the audition. Otherwise gradient-evaluate all alive candidates; merit; update
best merit / best point where strictly better (best point = the evaluated point);
gradients: non-finite → 0, then scale to norm ≤ 1 (factor min(1, 1/(‖g‖+1e-12)));
s += 1; Adam on alive rows: m = 0.9m + 0.1g, v = 0.99v + 0.01g²,
z −= η_s · (m/(1−0.9^s)) / (sqrt(v/(1−0.99^s)) + 1e-8),
η_s = 0.2·(0.1 + 0.9·(1 − s/90)).
A rung is "completed" only if all its steps ran. Feasible losses update best
feasible.

### 4.4 Admission (16 slots)
If no rung completed: chains = the 16 natives in screening order; note it.
Otherwise:
1. Library set L = every library candidate (alive or eliminated) with finite best
   merit. rank = 0-based position in a stable sort by best merit.
   p = clip(prior, 0.001, 0.999); shift = ln(p/(1−p)) if best merit < 1000 else 0.
   Order L by (rank − 3·shift) ascending, ties by rank.
2. Walk that order; skip a candidate whose library topology already has 2
   admitted; stop at 16 admitted.
3. If fewer than 16: fill from the currently-alive set minus the admitted ones
   (natives and alive library candidates, including ones skipped by the cap),
   by best merit ascending, ties by pool index.
4. Sort the 16 by best merit ascending (stable). Each chain starts at its
   candidate's best point; moments start at zero.
Note: no native slots are guaranteed (natives only enter via the fill).
Log: number admitted from library, topologies, their merits and priors, rungs
completed, steps, seconds, best merit.

## 5. Main loop

State per chain: z, m, v (zero), best merit (+inf), best point, last-kick progress
(−1e9). Step counter k from 0. Each iteration while not `budget_exceeded`:

1. k += 1. Gradient-evaluate all 16 (chunks of cs). merit per chain; update best
   feasible; at k = 1 log min/p25/median merit and feasible count.
2. Per-chain best: where merit < best merit, store merit and the evaluated z.
3. Gradient sanitize + clip (as 4.3). m = 0.9m + 0.1g; v = 0.99v + 0.01g²;
   bias correction uses the global k (never reset, also after moment resets).
4. Read prog now (after this step's evaluation).
5. At k = 1 set demes positionally: slots 0–7 → deme A, slots 8–15 → deme B
   (deme A = the 8 best audition merits). Log it.
6. If k is a multiple of 20, append (prog, copy of the 16 best merits) to history.
7. η = 0.2·(0.1 + 0.9·(1 − clip(prog,0,1))) (0.2 → 0.02 linear in prog);
   z −= η·m̂/(sqrt(v̂)+1e-8). **[S3]** No injection noise (σ = 0 in config).
8. NaN rescue: a chain is broken if its new z has any non-finite entry or this
   step's loss was non-finite. Broken with finite best merit: z = best point +
   0.1·N(0,I). Otherwise: z = clipped logit of a uniform draw inside bounds.
   Moments are not touched.
9. Selection (once each, at the first step with prog ≥ 0.5 and with prog ≥ 0.8).
   Score per chain = extrapolated merit (5.1). Within each deme separately:
   sort its 8 chains by score (stable; NaN scores last); first 4 = elites, last 4 =
   losers; drop from losers any chain with prog − last-kick progress < 0.1.
   Losers in order receive best point of elites in order (i-th loser ← i-th
   elite) + 0.05·N(0,I). Replaced chains keep their stored best merit/point.
   Then zero m and v for ALL 16 chains (even if nothing was replaced). Log prog,
   step, best score chain's best merit, median best merit.
10. Kicks (5.2), deme A then deme B.
11. Every 50 steps log prog, best and median best merit, η.

### 5.1 Extrapolated selection score
History H = snapshots with progress < prog − 0.02. If |H| < 5 or prog ≥ 0.97:
score = current best merit. Else W = the last max(4, ⌊2|H|/5⌋) snapshots;
per chain, slopes between consecutive snapshots of Δ(best merit)/Δ ln(prog)
(denominator magnitudes below 1e-9 replaced by 1e-9); slope = median, then
min(slope, 0); score = cur − slope·ln(prog); score = max(score, cur − 1).
Chains with non-finite cur or cur ≥ 1000 keep score = cur. Non-finite slope data
propagate (NaN score → ranked last).

### 5.2 Donor kicks
Fire rules (checked every step, after selection):
- Deme A (stagnation): keep the deme's last best (init +inf) and last-improve
  progress (init 0). If deme min best merit < last best − 1e-6: update both.
  Else if prog − last-improve ≥ 0.05 and 0.03 < prog ≤ 0.6: fire and set
  last-improve = prog.
- Deme B (schedule): for each scheduled point {0.32, 0.52} not yet consumed and
  ≤ prog, consume it; fire once if any were consumed this step and prog ≤ 0.6.
Kick of a deme: sort its 8 chains by best merit (stable); kicked = the last 3
(order: third-worst, second-worst, worst).
Donor pool: library entries with topology length equal to the target's and not
in its orbit; sort by (Hamming + 0.5·max(loss, −1)), ties by Hamming, then
library order; first 64; transplant each (3.2) to a bounded vector, u = (x −
lb)/(ub − lb). Reference set R = sigmoid(z) of all 16 chains except the kicked.
For each kicked chain in order: among unused pool candidates pick the one with the
largest minimum Euclidean distance (u space) to R (first on ties); remove it from
the pool; z = clipped logit of its bounded vector + 0.7·N(0,I); add its u to R.
(The pool is rebuilt per event; a donor may be reused in later events.) For all
kicked chains, even if the pool ran out: zero m and v rows, best merit = +inf
(best point untouched), last-kick progress = prog. Log step, prog, count, global
best merit.

## 6. After the loop
Nothing (no polish). Apply the fail-closed check (1.8) and return None.

## 7. Not needed (dead under this configuration)
Evolution-strategy stream; crossover; L-BFGS polish; iterate averaging; per-chain
trust-region learning rates; noise ladder and injection noise; screening cascade;
fingerprint metrics; corpus screening/admission; near-donor audition admission
and extra audition batches; boundary-biased or uniform random fill; spectral
niching (`sensitivities`); log reparameterization; penalty swap; kick
return-on-investment gate, patience stretch, novelty bookkeeping, elite-hop and
mixed kick modes, step-count patience, global (non-deme) kick schedule; deme-B
adaptive stagnation, deme-B culls/elite kicks; moment-keeping selection;
composite multi-donor fill; checkpointing, resume and resumed-progress
correction **[S4]** (no resume ⇒ prog = budget_progress_fraction); per-slot
bias-correction bookkeeping and update observations **[S5]** (bookkeeping only;
correction uses global k); trajectory recording. The npz arrays `X`, `M`, `L`,
`T` and all h5 power/sensitivity datasets are unused.

## 8. Constants
B 16; grad chunk 8 (probe order 8,16,12,6,4,2,1); value chunk 32 (fallback 8);
screen pool 1024 = 16 + 3×336, σ ∈ {0.15, 0.4, 0.9}; shortlist 64; dataset donors
16; donor score weight 0.5, loss floor −1; library cap 203; audition rungs
(512,20),(96,30),(32,40), cap 1800 s; Adam β1 0.9, β2 0.99, ε 1e-8, grad-norm clip
1.0 (+1e-12); lr 0.2, final fraction 0.1; merit offset 1000; improvement tol 1e-6;
prior weight 3, prior clip [0.001, 0.999], default prior 0.2; library slots 16,
per-topology cap 2; demes 8+8; selections at 0.5, 0.8, keep 0.5, clone noise 0.05,
history every 20 steps, window ⌊2/5⌋ min 4, min 5 points, lag 0.02, stop 0.97,
credit cap 1.0; kick patience 0.05, min prog 0.03, max prog 0.6, kick fraction
0.34 (→3), donor pool 64, kick noise 0.7, deme-B schedule {0.32, 0.52}, kick
protection 0.1; NaN rescue noise 0.1; logit clip 1e-12; log every 50 steps.

## 9. Acceptance tests (CPU, no simulator; put under `lab/tests/`)
1. Pair key of `('boundary01','power')` is `'boundary01'|'power'`; property token
   `power`.
2. Transplant: target keys a|mass, b|mass, c|reflectivity, d|tuning with bounds
   [0,10] each; donor {a|mass: 5, x|mass: 1, y|mass: 3, c|reflectivity: 12}
   (quoted keys) → [5, 3, 10, 5] (b = median{5,1,3}; c clipped; d midpoint).
3. `turn_topology('CGFBHHFHG-LSSLSSSSDSSL') == 'HDBEEFFEH-SSLSLSSLSDSS'`; four
   turns return the input; orbit size 4; orbit entries are excluded from both the
   audition candidates and the kick pool.
4. Main lr at prog 0, 0.5, 1 → 0.2, 0.11, 0.02. Audition η at s = 1, 45, 90 →
   0.198, 0.11, 0.02.
5. Audition with 16 natives + 203 library: alive sizes 219 → 96 → 32; natives
   alive in all rungs; exactly 90 steps if not time-capped; with a fake clock that
   exceeds 1800 s during rung 1, zero rungs complete and the natives are returned.
6. Admission: library merits [0.1, 0.2, 0.3, 1005, 0.4], priors
   [0.05, 0.5, 0.9, 0.9, 0.2], topologies [T1, T1, T2, T3, T1] → shifted scores
   [8.833, 1, −4.592, 4, 7.159], walk order [2, 1, 3, 4, 0]; with a 6-slot toy
   (slot cap min(16, 6)) and alive natives n0 (0.15), n1 (0.35): admitted
   {2,1,3,4}; fill adds lib 0 (0.1) and n0 (0.15); final order lib0, n0, lib1,
   lib2, lib4, lib3.
7. Extrapolation: one chain, history (0.1,1.0),(0.2,0.9),(0.3,0.8),(0.4,0.7),
   (0.45,0.65), cur 0.65, prog 0.5 → score ≈ 0.40906; with fewer than 5 eligible
   points → 0.65; cur 1005 → 1005.
8. Selection per deme: 4 elites, 4 losers; a loser kicked at prog 0.45 is
   protected at the 0.5 selection; moments are zero for all chains afterwards;
   replaced chains' best merit unchanged.
9. Kick firing with a scripted prog sequence: deme B fires once at the first
   prog ≥ 0.32 and once at ≥ 0.52, never if that step's prog > 0.6; deme A fires
   after 0.05 progress without a 1e-6 improvement, never at prog ≤ 0.03 or > 0.6;
   each kick touches exactly 3 chains, all from its own deme.
10. Kick diversity: with two pool candidates at u = 0.9·1 and u = 0.1·1 and all
    kept chains near u = 0.1, the first kicked chain receives the 0.9 donor.
11. Screening pool has 1024 rows whose first 16 equal the base; the first native
    is the lowest-merit pool row.
12. Library cap ordering on a synthetic set: prior descending, merit ascending,
    then library order.
