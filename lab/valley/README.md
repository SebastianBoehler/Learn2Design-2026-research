# VALLEY-inspired Learn2Design pilot

This research implementation follows §3 and Table 2 of [Sebastian Ament's VALLEY paper](../../docs/publications/preprint-202612/related/valley-2612.12932v1.tex). The paper describes an offline-refined donor library and leaves several implementation details open. This pilot uses a supplied library and records the choices below.

Run the commands from the repository root after `pip install -e ".[fast]"`, which installs `difo==0.2.0` from PyPI. `--core difo` imports `difo` and falls back to its legacy name `differometor_fast` (0.1.x, the cluster engine trees); `core.package` records which one ran.

```sh
export JAX_PLATFORMS=cpu OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
valley_library=.journal/day-review-20261011/fused2/data/assets/lib-v6.json
valley_output=$(mktemp -d /tmp/valley-pilot.XXXXXX)
export MPLCONFIGDIR="$valley_output/mpl"

PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' lab/tests/test_valley_*.py

.venv/bin/python -u -m lab.valley.parity --library "$valley_library" \
  --out "$valley_output/parity.json"

for core in difo reference; do
  for step in valley adam; do
    .venv/bin/python -u lab/valley/runner.py --step "$step" --core "$core" \
      --topology-seed 98591154 --optimizer-seed 1 --budget 120 --lanes 2 --chunk 1 \
      --library "$valley_library" --out "$valley_output/$core-$step"
  done
done

.venv/bin/python -u lab/valley/rescore.py --out "$valley_output/rescore.json" \
  "$valley_output"/*/result.json
```

## Implementation choices

| Paper ingredient | Status | Implementation |
|---|---|---|
| §3.1 Curvature and forgetting | Faithful | SR1 after each trial, including rejection. The skip factor is `1e-8`. Initialize `B = 1e-3 I`, then shrink each eigenvalue by `0.99` and add `0.01 * 1e-3` after each trial. |
| §3.1 Secular eigen-update | Faithful mechanism | Standard LAPACK DLAED4 solves the secular roots. Close or negligible poles use `8 eps * max(abs(lambda_i), 1e-12)` per eigenvalue. Reconstruct eigenvectors using the root-relative pole differences. `--eig-update fresh` selects dense `eigh` as an explicit ablation. The author's root solver is unavailable. |
| §3.1 Step and radius | Faithful | Absolute eigenvalues floored at `1e-12`, `kappa = 0.05`, Sherman–Morrison in the eigenbasis and bisection. Initial radius `0.1`, acceptance threshold `1e-4`, shrink factor `0.7` below ratio `0.25`, and growth factor `4` above `0.75` when the step uses at least `0.8` of the radius. Radius cap `100`. A nonfinite trial gradient triggers rejection and skips SR1. |
| §3.2 Scalar coordinates | Faithful | Bounded Objective with `S = 10`, sine-squared scaling, and log coordinates for masses and lengths. JAX differentiates the chart to pull the bounded gradient back to `y`. |
| §3.2 Mirror and beamsplitter chart | Deviation at exact reflectivity bounds | Use the paper's polar chart with mirror gamma `2` and beamsplitter gamma `sqrt(2)` (set by `--beamsplitter-gamma`). Scale reflectivity into dfbench's actual `[1e-12, 1-1e-12]` interval. The inverse uses the principal radial/preferred angle branch. Tunings are periodic, as in the paper, so donor tunings outside (−90°, 90°] (mirrors) wrap. The simulator is not exactly periodic (phase 2·rad(t)·(1+f/F0)), and deep competition endpoints at ±360° lose up to 0.3 under the round trip (st1 r4-c10: −0.820 → −0.521). Transferred starts are almost unaffected: 7 of 48 move by more than 0.01. |
| §3.2 Squeezer chart | Unknown radial map | Use the same two-dimensional chart, with bounded dB proportional to the magnitude of the radial sine. Use twice the physical squeeze angle as the polar phase, consistent with Differometor's squeezing covariance. At the exact polar origin choose zero angle and a finite pullback. |
| §3.2 Power constraints | Faithful default | Keep the three stock caps and sum the stock squashed ReLU penalty. Default `--penalty-weight 1`. Physical feasibility comes from Objective aux and remains independent of the weight. |
| §3.3 Batching and pruning | Faithful under stated interpretation | Default 48 lanes, chunks up to 12, and `--rungs 500,1000,2000,4000`. Keep the better half rounded up, with at least four when available. Rank by best observed feasible loss and break ties by starting lane index. Count startup and roughness probes alongside trials. |
| §3.3 Finalists | Interpretation (Dec 11 review) | Default `--finalist-queries 0`: finalists run to the clock. The paper's "about 20k" matches the clock on its H100; a hard 20k cap would idle ~1 h on faster hardware. `--finalist-queries 20000` restores the cap; `--finalist-queries-mode additional` counts it after the last rung. Reserve lanes paused at the final cut. After 256 consecutive queries below radius `1e-12`, resume the best remaining reserve with its existing state. |
| §3.4 Donor pool | Data deviation | Use the 48 lowest-loss size-3 entries from the supplied data, one per D4 orbit, excluding the target's own orbit by default (`--allow-target-donor` keeps it). lib-v6 holds every R3 development topology, and r3-c2 and fx-c2 sit in the top-48 pool; the paper's hidden targets are never in its library. R4 cases are absent from lib-v6. Use lib-v5/lib-v6 JSON or `dataset/dataset.h5`. The latter uses the released losses and the dataset's parameter index map. Ament's refined donor library is unavailable. |
| §3.4 Placement and transfer | Deviation: C4 only (Dec 11 review) | Maximize same-code cell and port agreement over the four rotations, identity first. The repository's C4 renaming is physically exact (each rotation of a −0.8554 donor reproduces its loss within 3e-5). The added reflection is not: every mirrored placement scored +1.61, and no tuning-sign variant repaired it, so `placement(..., reflections=True)` is opt-in until someone verifies a reflection map. Pool deduplication still uses D4 strings. Transfer matching names. Average the donor's available values of each property for missing names. A donor without any value of a required property raises an error. For a tied target group average matching members. |
| §3.5 Roughness | Unknown estimator and probe bookkeeping | Use `--roughness-scatter 3e-8` as a fixed estimate. On a qualifying rejection, make the two actual `y ± 1e-12 u` queries, update only the incumbent's comparison loss by averaging their sensitivity losses and keeping its penalty, and restore the saved radius when a later ratio is at least `0.25`. Apply forgetting on probes. Probe gradients aren't used as SR1 secants. |
| Table 2 Adam comparison | Paired control (fixed Dec 11) | Bias-corrected Adam with default global gradient norm clip `1`, same lanes, halving, starts and chart. Default `--adam-mode plain`: Adam moves on every finite trial, with no radius, acceptance test or roughness probes, because Table 2 lists "SR1 step in VALLEY's framework" as a separate row. `--adam-mode trust` keeps the earlier hybrid inside VALLEY's acceptance and radius. Choose one `--adam-lr` from `0.003, 0.01, 0.03`; the paper's 24-setting search is unavailable. |
| Donor-free starts (Dec 12) | Extension | `--starts uniform` draws each lane uniformly inside the stock parameter box (0.1 % margin), the organizers' random-search distribution. `--starts chart-uniform` draws uniformly in chart coordinates: scalars on `[0, S]` (arcsine law in the parameter), mirror and squeezer pairs uniform in polar radius on `[0, S]` and angle. Both seed from the optimizer seed on streams separate from the lanes'. The paper prices replacing its donors by 48 Sobol starts at 0.58. |
| Recycled finalist slots (Dec 12) | Extension | `--allocation recycle --rungs R --slots N` makes one cut at `R` queries, keeps `N` finalists and pauses the rest in rank order. A finalist leaves its slot when its best feasible loss gains less than `--settle-tolerance` (3e-4) over `--settle-window` (16,000) queries, when a full window passes without any feasible point, or when its radius collapses. The best paused lane continues from its own state. Rationale and replay: `docs/research/2026-12-12-valley-theory-fable.md` §4, §6. Lane bound 1,536. |
| Probe and refine (Dec 12) | Extension | `--allocation probe` runs every start on the 10-frequency grid under coarse halving (`--probe-rungs`, default 500:1000) up to `--probe-queries` (2,000). It then keeps up to `--basins` (24) best coarse endpoints at least `--basin-separation` (0.01 RMS in the unit box) apart and starts `--per-basin` fresh full-grid lanes at each, with new curvature, the extra copies jittered by `--basin-jitter` in chart coordinates. The refine lanes follow `--rungs` and run to the clock. Coarse rows share the wall clock but are never scored. Code: `probe.py`; board: `docs/research/2026-12-12-global-search-board.md`. |
| Start files (Dec 12) | Extension | `--starts file --start-file NAME` starts one lane per row of a JSON file `{schema: learn2design.valley.starts.v1, topology_seed, designs, provenance}` with bounded physical designs in lane order. The runner refuses a wrong topology seed, shape or parameter order and any value that is nonfinite or not strictly inside the box, clips nothing, and records the file's SHA-256 and provenance in `result.library`. NAME is a bare name (no path separator, as the cluster flag check demands) inside `$VALLEY_STARTS`, by default `starts/` beside the engine tree (`$R/starts` on the clusters): `NAME.json` is one file, any other NAME a set `NAME/t<topology-seed>.json`, so one batch flag serves every case. Start files are copied to `$R/starts` by hand; they are outside the deploy map. Lane streams and every other start path are unchanged. K1 cells: `lab/valley_next/k1/`, `docs/research/2026-12-12-k1-protocol.md`. |
| Pilot-only coarse grid | Extension | Reuse the HX1/FL1 implementation of `--nfreq 10`. It generates a fresh 20–5,000 Hz log grid with 10 entries, including both endpoints. Stock 50 uses the same range with 50 entries. The explicit difo coarse path enables the package's unverified-grid option. |

## Reading the results

- `result.json` records the best feasible loss, curves against Objective time and counted queries, the library and source identities, all lane endpoints, query totals, timing and phase events. A no-feasible run has a null score and a failed status. `queries.jsonl.gz` (gzip text; pilot b150–b153 wrote plain `queries.jsonl`, compressed afterwards) contains every completed evaluator row, including a batch that returned after Objective stopped admitting results.
- Per-row timing apportions evaluator and compilation time evenly across the batch. JAX monitoring events supply the compilation duration, including tracing and lowering. The row also records chart time and host optimizer time. Setup happens before the scored Objective clock.
- `parity.json` contains the exact sampled coordinates, losses, gradient agreement, feasibility and ranks. The gate requires every row to be finite, absolute loss error within `1e-6 + 1e-6 * abs(reference)`, relative gradient norm error at most `1e-4`, cosine at least `0.9999`, and matching feasibility. Rank correlation uses the reference core at both frequencies and does not affect the evaluator gate.
- Rescoring uses the saved bounded endpoints directly, verifies topology and parameter order, and reports reference loss, sensitivity loss, penalty and physical feasibility.

## Cluster runs (lab toolkit)

`cluster_entry.py` is the `runner`-kind method for `bin/lab run submit --kind runner`. The job scripts run it from
`$R/fused2` with `LAB_SRC=$R/src`. The package is deployed to `$R/src/pkg/lab/valley` (the `deploy` entries in
`lab/agentkit/project.json`), `VALLEY_FUSED` defaults to the engine tree for `symmetry.py`, and the donor library is
`$R/libs/lib-v6.json` unless `VALLEY_LIBRARY` is set. The job's S2fTX `--library assets/lib-v5.json` is replaced, and
arm settings go in `--flags` as plain tokens (for example `--flags "--step adam --core difo"`). On the clusters the
fast core is `differometor_fast` 0.1.0 from the GS1-G `dff` tree; the deep-point parity check in
`.journal/day-review-20261011/fused2/data/valley-20261211/opus-review/` covers both 0.1.0 and difo 0.2.0.

On a 40 GB A100 (Galvani) the reference core needs `--chunk 4`: at 12 rows per call it allocates 34 GiB (job 3222958). difo and 80 GB H100s run the default chunk of 12.
