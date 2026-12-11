# Fidelity review of lab/valley against the VALLEY paper (Dec 11, 2026)

Reviewer: Claude Opus 5.5 sub-agent, independent of the Codex implementation. Spec: `docs/publications/preprint-202612/related/valley-2612.12932v1.tex` §3, Algorithm 1, Table 2.
Verdict for a GPU pilot: **PASS WITH FIXES**. The fixes are in the working tree, uncommitted. 23 valley tests pass.

## Fixes made
1. **Reflection placements were not physical.** On donor `CAHEFGDDG-LSSSLSSLDLLS` (library −0.8554), the four rotations reproduce the loss within 3e-5. All four mirrored placements score +1.614, and none of the 16 tuning-sign variants (beamsplitter, l/r mirror, t/b mirror, angles) repairs this (`raw/d4.log`, `raw/reflect0.log`). `placement()` now searches rotations only; `reflections=True` is opt-in. Pool deduplication keeps D4 strings.
2. **Target leakage.** lib-v6 contains every R3/HX development topology, and r3-c2 and fx-c2 sit in the 48-donor pool themselves (`raw/leakage.log`). The pool now excludes the target's own D4 orbit by default; `--allow-target-donor` restores the old behaviour. The R4 cases are absent from lib-v6.
3. **Adam control.** Table 2 lists "SR1 step in VALLEY's framework" as a separate row, so "Adam with clipping" replaces the whole loop. The default `--adam-mode plain` moves on every finite trial, with no radius, acceptance test or probes. The Codex hybrid is `--adam-mode trust`; it rejected every trial in which momentum opposed the gradient (m ≤ 0 → ρ = −∞).
4. **Finalist cap.** The default is now `--finalist-queries 0` (run to the clock). "About 20k" is what the clock gave on the paper's H100; a hard cap would idle the GPU on faster hardware.
5. **Cluster engine import.** `--core difo` imports `difo` and falls back to `differometor_fast`, recording `core.package`.

## Verified as faithful (numerics in `raw/numerics.log`)
- Step (eq. 2): Sherman–Morrison in the eigenbasis equals the dense solve. μ is the smallest shift that fits the radius: 1,843 constrained cases, and the step at μ(1−1e-10) always exceeds Δ. p(0) = p_N/(1+δ²/κ) holds to 2e-7. The predicted decrease m = ½(−gᵀp + μ‖p‖²) is exactly the decrease of the *damped* quadratic model (H = Q|Λ|Qᵀ + ggᵀ/κ), so the paper is self-consistent (test added).
- SR1, skip rule, B0 and forgetting: they run in the order of Algorithm 1 and on rejected trials. The secular update over 3,000 random, stiff (1e-12…1e16), tied and partly zero-weight cases reaches residual 2e-13 relative and eigenvalue error 4e-15, with orthogonality loss of at most 7e-11. Soft eigenvalues beside 1e14–1e16 poles are accurate to 1e-10 relative in 598 of 600 cases; dense `eigh` gets them wrong, even the sign. A 3,000-query stiff run keeps orthogonality at 1.5e-12.
- Trust region: the constants are correct. A nonfinite trial gives ρ = −∞: it shrinks the radius and skips SR1, but forgetting still applies.
- Chart: γ = 2 for mirrors and √2 for beamsplitters matches differometor's phase 2·rad(t)·cos α. Tuning bounds are ±360°, so nothing is clipped. Mapping R into [1e-12, 1−1e-12] is affine and does not break the origin's interior property: near-origin mirrors carry large gradients. Only an exactly-zero (a,b) has a zero pullback, and no start lands there. The squeezer map (dB ∝ |sin|, phase = 2·angle) matches the sinh(2r)·e^{2iφ} covariance, so the physics is smooth in (a,b).
- Lanes: 48 → 24 → 12 → 6 → 4, ranked by best feasible sensitivity; paused lanes are not evaluated; replacement comes from the last cut, best first; Objective and lane query counts agree.

## Deep-point parity (st1 R4 endpoints, 10 topologies; `deep-parity-summary.json`)
- At the same chart point, difo 0.2.0 and differometor_fast 0.1.0 agree with the reference within 8e-9 to 2.1e-6 in loss (median about 8e-8). Gradient relative error is 8e-7 to 5e-5, cosine is 1.0000000, and feasibility never differs (33 points per case).
- The stored cluster losses are reproduced by the 0.1.0 export (f7d407e) within about 1e-11. difo 0.2.0 differs from 0.1.0 by up to 5e-7 at these points, which is below the reference's own roughness.
- Roughness under ±1e-12 perturbations (std after averaging each ± pair): the reference core shows 2e-10 to 1.6e-6, typically about 5e-8, consistent with the paper's 3e-8. difo 0.2.0 shows about 1e-13 and dff 0.1.0 about 1e-11, so the fast cores are 100–1000× smoother. The 3e-8 rule is calibrated for the reference evaluator.
- Chart round trip: periodic tunings wrap ±360° mirror tunings. At deep endpoints this changes the loss by up to 0.3 (r4-c10: −0.820 → −0.521; r4-c8 becomes infeasible) because the simulator is not exactly periodic. Of 48 transferred starts, 7 change by more than 0.01 (`raw/startwrap-r4c10.log`).

## Cluster engine
- The runner imported only `difo` (0.2.0). Ferranti and Galvani trees ship `differometor_fast` 0.1.0, so before fix 5 the run would have failed with ModuleNotFoundError. The 0.1.0 `make_fast_objective` accepts every argument the runner passes.
- The runner still will not run unmodified under `lab/agentkit/*/job.sbatch`. `starts.py` loads `ROOT/.journal/day-review-20261011/fused2/symmetry.py` and the default library from the same tree, but the cluster layout is `$R/fused2`. The `runner` job kind also prepends `--library assets/lib-v5.json`, so `LAB_FLAGS` must override it with lib-v6. Deployment needs a mirrored `.journal/...` path or a wrapper that sets them.
