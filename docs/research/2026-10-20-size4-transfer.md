# Size-4 transfer: parity, test design, CPU pilot (October 20, 2026)

Question: does S2fTX with 3x3 donors transfer to 4x4 UIFO grids, on broadband and on GraviTune bands?
This is O1(b) in [transfer testbeds](2026-10-19-transfer-testbeds.md). Everything here ran locally on
CPU. No cluster resources were used.

**Short answer.** The precondition holds: differometor-fast is exact at size 4 on broadband, supernova and
29_166, at random points and at all three size-4 dataset designs with negative loss. The local pilot shows that donor
*structure* helps early descent at size 4: embedded donors beat the shuffled-donor control in 6/6
cells. However, embedding the donors as sub-blocks did not beat S2fTX's plain name-based transplant
(3/6). No run reached negative loss, so the pilot says nothing about final depth. That needs the GPU
stages below. The full S2fTX run at size 4 has not been completed end to end (the CPU smoke test was
stopped by memory pressure).

## 1. Parity at size 4 (precondition)

Harness: differometor-fast's own `scripts/parity.py`, rebound to size 4 by
`lab/transfer/size4/parity4.py`, plus `deep_check.py` for stored designs. Implementations compared:
`ref` (plain differometor 0.0.5), `refin` (differometor + 3 float64 refinement steps, the yardstick),
`fast` (default root-LU engine) and `dense` (fallback). Protocol: per topology, 2 random points
(z ~ N(0, 2²)) and 1 saturated/near-resonant point, the health screen, and pivot statistics.

| Grid | Topologies / points | fast vs refin, loss / grad (max) | dense vs refin | plain differometor vs refin | Feasibility | Screen flags | Max pivot growth |
|---|---|---|---|---|---|---|---|
| dfbench broadband | 6 / 18 | 5.4e-13 / 1.7e-12 | 2.9e-14 / 1.2e-12 | 3.7e-10 / 4.3e-8 | identical | 0 | 1.5e5 |
| GraviTune supernova | 4 / 12 | 4.4e-14 / 1.0e-12 | 4.7e-14 / 1.0e-12 | 3.6e-10 / 3.0e-8 | identical | 0 | 1.5e5 |
| GraviTune 29_166 | 4 / 12 | 5.0e-13 / 5.8e-12 | 1.8e-13 / 2.6e-12 | 2.0e-10 / 6.8e-9 | identical | 0 | 1.5e5 |

No point fails the protocol's tolerance (1e-12 loss, 1e-9 gradient, or within 10× the conditioning
floor). As at size 3, plain differometor is the least accurate of the three implementations.

**Deep designs.** Random points do not test the regime where the root engine failed at size 3 on the
≤ 10 Hz bands. So `deep_check.py` evaluates the best size-4 setups in `dataset/dataset.h5`, using their
stored topology strings and bounded parameters:

| Design (dataset index, stored broadband loss) | Grid | Refined loss | fast vs refin, loss / grad | plain differometor vs refin, loss |
|---|---|---|---|---|
| 5909 (−0.15487) | broadband / supernova / 29_166 | −0.15487 / −0.16944 / −0.07707 | ≤ 3.7e-11 / ≤ 5.4e-11 | 7.7e-7 – 1.6e-6 |
| 5997 (−0.08304) | broadband / supernova / 29_166 | −0.08304 / −0.00793 / −0.17779 | ≤ 5.6e-13 / ≤ 3.0e-12 | 1.0e-9 – 1.4e-8 |
| 5996 (−0.03147) | broadband / supernova / 29_166 | −0.03147 / +0.00390 / −0.02512 | ≤ 2.9e-12 / ≤ 2.0e-12 | 4.6e-10 – 3.4e-9 |

These are all the size-4 setups in the dataset with negative loss. All 9 points are feasible under
every implementation, and dense agrees as closely as fast does. Maximum pivot growth at these points
is 4.7e3. At design 5909, fast is five orders of magnitude closer to the refined value than plain
differometor. The strict 1e-12 loss tolerance is exceeded by up to 37× there; the conditioning floor
was not measured at these points. Rows are in `docs/research/size4-20261020/parity_deep.jsonl`.

**Reading.** The parity gate passes for size 4 on these three grids with the default `root` engine.
Do not extend this to the seven ≤ 10 Hz bands, which need their own run with `kind=dense` (as at size 3).
The `VERIFIED_CONFIGS` registry in differometor-fast is unchanged; runs use `allow_unverified=True`
and cite this note.

## 2. Test design

**Donor mapping (`embed_library.py`).** A 3x3 donor is placed at each of the four sub-block offsets
(di, dj) ∈ {0, 1}² of the 4x4 grid. Every component index shifts with the donor. A name is kept only
if it lands on a component of the same role: a cell maps to a cell, a port to a rim port. So a donor
port survives only where the donor's edge lies on the target's edge. Tied lengths also yield their
single-name parts, because the tie pattern differs between sizes. S2fTX's own `transplant` fills the
remaining target keys with the donor's per-property median. Each embedded entry gets a 4x4 topology
string with `?` in the cells and ports the donor does not cover, so S2fTX's Hamming-ranked kick pool
works. Without this, `rank_donors` drops every donor at size 4 because the topology lengths differ.
Library v1 (800 entries) becomes 3200 candidates, and S2fTX caps them at 203 by prior and transplanted
merit, as usual. The shuffled control is `lib-v1-shuffled.json`, embedded the same way. About 46 % of
a target's keys come from the donor; the rest are medians.

**Runner (`run_s4.py`).** This runs `fused2/fused_runner.py` unchanged (S2fTX defaults, same CLI and
`result.json`) with the objective factory rebound to `size=4` and `allow_unverified=True`. `--topology`
accepts a dataset topology string. `--self-check` is refused, because fused_runner's check rebuilds a
size-3 problem. Verify the best designs afterwards with `deep_check.py` or `parity4.py --designs`.

**Arms** (same topology, grid and optimizer seed 2026102001; topology and optimizer seeds stay separate):

| Arm | Library | What it isolates |
|---|---|---|
| E | v1 embedded at 4 offsets | treatment |
| B | empty (`lib-empty.json`) | donors vs no donors |
| C | shuffled v1, embedded | design structure vs value marginals |
| N (optional) | v1 unmodified (name transplant, no kicks) | whether the embedding matters |

**Topologies.** Seven seeds from `default_rng(20261020)` plus D1 = dataset index 5909
(`AAABGEDEBCFFHCFE-SLSSSSLSSDSLSLLS`, the only size-4 setup with a reference: −0.155 broadband,
−0.169 on supernova when re-scored). **Grids:** broadband and supernova first, then 29_166.

**Predeclared readings** (the T1 rules, pooled over grids):
- Donors transfer to size 4 iff E beats B by mean Δ ≤ −0.02 with ≥ 70 % of pairs better.
- Structure transfers iff E beats C by the same rule. If C ≈ E, the gain comes from value marginals.
- Embedding matters iff E beats N by the same rule. Otherwise use the simpler N.
- Anchor: E on D1 against the dataset's −0.155 (broadband).
- Every reported best is re-verified with `deep_check.py`.

As before, a short or budget-limited screen does not reject the family.

## 3. CPU pilot (start quality, not S2fTX)

A CPU does ~2 size-4 evaluations per second: value 0.46 s and value+grad 0.53 s per point, against
0.17 s and 0.22 s at size 3 on the same machine under the same load, i.e. ~2.5× per evaluation. A
2 h S2fTX run needs ~10⁵ evaluations, so it cannot run locally.

`start_pilot.py` instead measures the first thing transfer must change, using S2fTX's own
`transplant`, `merit` and Adam (LR 0.2 → 0.02, S2fT gradient clip):
1. Draw 192 starts per arm and value-evaluate them.
2. Run 80 Adam steps on each arm's top 8.

The arms here are E, C, N and R (uniform random). The pilot covers 3 topologies (D1, 1828801757,
1868046628) × 2 grids. The two grids share each topology's start draws, so this is 3 independent
topologies, not 6.

| Paired over 6 cells | Best after Adam, mean Δ (better) | Top-8 median after Adam, mean Δ (better) |
|---|---|---|
| E − C (shuffled) | −1.26 (6/6) | −1.60 (6/6) |
| E − R (random) | −3.88 (6/6) | −2.98 (6/6) |
| E − N (name transplant) | +0.03 (3/6) | −0.62 (4/6) |
| N − C | −1.28 (6/6) | −0.97 (4/6) |

Best losses after 80 steps: E 0.52–1.14, N 0.17–1.64, C 1.68–3.26, R 4.50–4.92. Starts were feasible
for 67–76 % of E draws, 78–83 % of N draws and 4–7 % of R draws. Raw rows are in `docs/research/size4-20261020/pilot.jsonl`.

**Reading.**
- 3x3 design structure carries useful information into a 4x4 grid: real donors beat the same donors
  with their values shuffled, and the gap widens under descent.
- The sub-block embedding is not yet shown to beat name-based transplant. At offset (0, 0), the name
  transplant is almost the same mapping, and E spends three quarters of its draws on the other offsets.
- Every loss is still positive. The size-3 band runs reach −0.4 to −0.9 only after the audition,
  commit and ~10⁵ evaluations. Final depth is untested.

**End-to-end smoke test (incomplete).** `run_s4.py` was started on CPU (E, topology 1828801757,
broadband, 1200 s budget). It built the size-4 fast objective, loaded the 3200-entry embedded library
and reached S2fTX's fused-kernel precompile (`jit_fused`, >2 min per compile). The machine was out of
memory (other sessions; <100 MB free, ~40 % system CPU), so I stopped it after 67 min, before
`start_logging`. Whether S2fTX's warmup and main loop run at size 4 is therefore **not yet verified**.
That is the job of GPU stage 0.

## 4. Decision-changing check and compute (nothing launched)

**First check: a GPU throughput and smoke stage.** It is one A100 job of ~20 min: the microbenchmark
via `--eval-equivalent`, then a 600 s E run on D1. It answers two questions. Does S2fTX's warmup fit at
size 4? Is the size-4 cost per evaluation on GPU near the 2.5× seen on CPU? If it is ≥ 4×, the budget
below doubles or the topology count halves.

**Stage 1 (if the smoke passes).** E, B and C × 8 topologies × {broadband, supernova} × 4 h = 48 runs,
**~192 A100-hours**. Adding N costs 16 more runs (+64 h).
- Why 4 h: size-3 S2fTX makes ~110 evaluations/s on an A100 (≈ 3.2×10⁵ logged per 2 h, Galvani
  Oct 20 results). At ~2.5× cost, 4 h at size 4 buys about the evaluation count of 1.6 h at size 3.
- What would change the plan: if E does not beat B under the rule, the donor claim stops at size 3,
  and the paper reports size 4 as a negative result (with parity). 29_166 and more topologies follow
  only if stage 1 passes.

No cluster or RunPod resource has been touched. Launching stage 0 needs the user's explicit request,
following `docs/operations/mlcloud.md`.

## Files

`lab/transfer/size4/`: `parity4.py`, `deep_check.py`, `embed_library.py`, `run_s4.py`,
`start_pilot.py`. Tests: `lab/tests/test_size4_embed.py`. Libraries, raw parity and pilot rows are in
`run_data/size4/` (gitignored). Parity rows, parity summaries and pilot rows are copied to `docs/research/size4-20261020/`.
