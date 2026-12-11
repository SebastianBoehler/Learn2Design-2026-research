# Adversarial review of the December 2026 preprint plan (after VALLEY)

Reviewer stance: optimisation researcher, GW instrument physicist, statistician. Written 2026-12-11 from
`technical_report/arxiv/main.tex`, `docs/publications/numbers.yaml`, the Oct 17 and Oct 30 research notes, the
research guide, difo-public, and the VALLEY TeX (`related/valley-2612.12932v1.tex`). No compute was run.
Numbers below come from those files; derived figures are marked "derived".

## 0. The one-paragraph verdict

VALLEY changes the story more than the plan admits. Its ablation (Adam step 0.86 worse; L-BFGS restarted 2.64
worse; warm starts 0.58; 48 lanes with halving 0.34) says the leaders' advantage is mostly **local convergence quality in
stiff, indefinite valleys**. Our draft attributes the residual gap to the design family's power ceiling and to "reaching the
basin early". Both readings were measured with Adam-type polish, so they may describe an Adam floor rather than a
property of the designs. Our clearest contributions are difo (exact, fast, plus a demonstrated accuracy defect in the
reference solver), the resonance-lock mechanism, the open-circulator vacuum defect, the instability of all analysed
deep designs, and a calibrated set of negative results. "Faster simulation helps VALLEY" is a plausible *secondary*
result. Its expected size at 4 h is close to what one 10-topology draw can resolve, so a pilot must be designed so that
a null result is still informative.

## 1. Novelty after VALLEY

### 1.1 What is genuinely new and publishable

| Contribution | Novelty | Why |
|---|---|---|
| difo: exact sparse static-pattern solver, 13–21× kernel throughput on H100 at full accuracy, 2–3 orders less memory | **High**, but it already has its own preprint | No other exact, differentiable, GPU-fast UIFO solver exists. The closest prior work is a *learned surrogate* (Ruiz-Gonzalez et al. 2025, "sprout"), which is approximate. In this preprint, cite difo and summarise it in one paragraph; do not publish it twice. |
| The reference solver's accuracy defect (dark-port carrier amplitudes ~1e-18 of the largest give O(1) relative error from plain LU; up to 1.5e-3 relative loss and 6.9e-2 relative gradient error at saturated points) | **High, and newly relevant** | VALLEY reports "deterministic but rough" values, with 3e-8 scatter, and adds a roughness rule (worth 0.02) plus SR1 skip rules. Part of that roughness may be this solver error. SR1 secant pairs built from gradients with 7 % error deep in a valley are corrupted. This is a concrete, testable link between our work and the winner's method (see 2.4 and 3, idea 2). |
| Resonance-lock explanation of transfer (68 % of the generic-vs-transfer gap closed by snapping tunings; 81 % of tunings within 0.01° of k·180°) | **Medium-high** | VALLEY measures how much warm starts are worth (0.58) and observes that transfers keep the "mirror lattice and arm cavities" but break the laser and readout network (median arrival +7.5). We supply the mechanism. The two results are complementary: cite VALLEY's magnitude and give our mechanism. |
| Open-circulator vacuum defect in Differometor 0.0.5 (−1.135 → +0.61, Finesse-confirmed) | **High** (errata-class) | Independent, verifiable, and it affects published dataset rankings (GraviTune). |
| Deep-design physics: series MW arms, light mirrors, ponderomotive/optical-spring gain; **all 133 analysed designs have unstable modes** | **Medium-high** | Concerns the whole field, including VALLEY's −1.18/−1.24/−1.32 designs, which are probably unstable too. Phrase it as a property of the benchmark objective, not of one team. |
| Noise calibration: same-code rerun null (≈0.08 per topology pair at 20 min, ≈0.1 per case and up to 0.33 at 4 h); cross-cluster non-reproducibility; checkpoint values as upper bounds | **Medium** (methodology) | Rare in competition reports, and needed to read any of VALLEY's or our deltas. |
| Coarse-first frequency grids (10 of 50) | **Low** | Multi-fidelity optimisation is old: space mapping (Bandler 1994), trust-region model management (Alexandrov 1998), and the survey of Peherstorfer et al. (2018). Our 4-h advantage is unresolved (0.079, CI −0.020 to 0.181). Rank correlation ≥ 0.993 over 192 transplants is inflated by the range of the sample and says little about ranking among near-converged lanes 0.01 apart. Put it in the appendix as a screening tool. |
| Negative results (flow-matching starts, larger libraries ±0.01, skeleton flips, block rebuilds, type-matched transplants, relaxed power limits) | **Medium** | Useful once each is scoped to its optimiser and horizon. After VALLEY, several of them must be re-labelled "under Adam" (1.2). |

### 1.2 Claims VALLEY weakens or contradicts

1. **"Speed is not the main lever"** (arXiv §6.1 heading). This was measured only with S2fT, an Adam-based method that is
   still descending at 240 min. Our own dose-response is roughly log-linear: 5× evaluations gave −0.078 and 13× gave
   −0.162 on Round 3, and about 24× (23.75×) gave −0.131 on Round 4. That is about 0.03–0.045 per doubling (derived). VALLEY's own
   curve gains 0.127 from 60 to 120 min and 0.023 from 120 to 240 min. Its value of speed is therefore *horizon-dependent*:
   large before about 2 h, small at 4 h. At 30 min, 5–10× cheaper queries could move VALLEY from −0.52 to about −0.9.
   **Rewrite the heading as "For our Adam-based method, about 24× evaluations close about a quarter of the gap."**
2. **"The gap is set early" / "the lever is reaching the deep basin early"** (arXiv §5, §6.2). First place was
   *not* deep early (−0.07 at 15 min, −0.52 at 30 min on 50 topologies) and built its lead after about 2 h. The
   coarse-first motivation is weakened for the winner. It holds only for 2nd and 3rd place. State this explicitly.
3. **"Our designs are limited by power"; polishing for 150 min gains only 0.042; doubling the limits reaches −0.809**
   (arXiv §7). The polish was done with Adam. VALLEY shows that a better step is worth 0.86 in its pipeline and that
   finalists stall at power-limit *kinks* where the penalty is non-differentiable. Our "family ceiling" may really be
   an *optimiser* ceiling. **This is the most important correctness risk in the draft. It is decided cheaply in 2.5.**
4. **H2H: "the gap to rank 1 is in the main loop, not the start".** VALLEY supports this. Cite it as agreement.
5. **"Larger libraries change 4 h by ±0.01"** against VALLEY's "refined library 0.07". The relevant property is
   refinement depth, not library size. Our libraries were refined with Adam.
6. **Early commit to 1–2 chains at ⅓ of the budget** against VALLEY's four finalists chosen after 4k queries (single lane
   vs 48 with halving: 0.34). This is consistent with the AN1 lesson ("keeping a found deep valley").
7. **Earlier "QN architecture lost" (Oct review)**: VALLEY's ablation (L-BFGS 2.64 and a textbook SR1 trust region 0.56
   worse) explains this as naive quasi-Newton failing, not curvature methods in general. Say so.

### 1.3 Prior art the preprint must cite (all verified, see §5)

- **Domain**: Krenn, Drori, Adhikari, PRX 2025 (UIFO); Ruiz-Gonzalez et al. 2025 (neural surrogates for UIFO design, the
  closest "faster simulation" prior work); Richardson et al. PRD 2022 (gradient design optimisation for squeezed light);
  Krenn et al. PRL 2016 (automated design lineage); Differometor, dfbench, GraviTune, Finesse (already in the bib).
- **Adjoint/inverse design** (difo's lineage): Molesky et al. 2018; Jensen & Sigmund 2011; Lalau-Keraly et al. 2013;
  Hughes et al. 2018; Minkov et al. 2020 (autodiff inverse design).
- **Optimisers**: VALLEY (Ament 2026); Dauphin et al. 2014; Nocedal & Wright and the SR1 classics *as cited by VALLEY*;
  Pearlmutter 1994 (exact HVPs); Martens 2010 (Hessian-free); Lewis & Overton 2013 and Curtis, Mitchell & Overton 2017
  (quasi-Newton on non-smooth/constrained problems: the power-limit kinks).
- **Allocation and fidelity**: Karnin 2013, Jamieson & Talwalkar 2016, Li et al. 2018 (already cited); ASHA (Li et al.
  2020); PBT (Jaderberg 2017); Domhan et al. 2015 and Swersky et al. 2014 (learning-curve stopping); Kandasamy et al. 2017;
  Peherstorfer et al. 2018; Alexandrov et al. 1998; Bandler et al. 1994.
- **Warm starts / global**: Feurer et al. 2015 (meta-learned warm starts); Wales & Doye 1997 (basin hopping).
- **Chaos and benchmarking**: Metz et al. 2021 (chaotic differentiable iteration); Moré & Wild 2009 (data profiles);
  Hansen et al. 2021 (COCO).

## 2. Controls for "faster simulation helps VALLEY"

### 2.1 Confounders that could fake or hide the effect

| Confounder | How it fakes or hides the effect | Control |
|---|---|---|
| Per-query cost depends on batch size | VALLEY batches up to 12 because the reference evaluator runs out of memory (batch 32 needs 100.6 GB). difo fits 48 or more. The gain then partly comes from *batching*, and the late phase with 4 finalists cannot fill the GPU. | Measure queries/s at batch 4, 12, 24 and 48 for both evaluators on the same H100. Report the speed-up per phase. |
| GPU type | The reference is memory-bound (0.12 FLOP/byte), so the difo/reference ratio differs between A100 and H100. | Take timing claims only from H100 (Ferranti). Run A100 jobs in query space only. |
| Compilation | difo's first call takes tens of seconds, and split's compile took 190–275 s. That is 2 % of 4 h but 15 % of a 30-min pilot. | Charge compilation on the clock. Report it separately. |
| **Optimiser overhead (Amdahl)** | Each VALLEY step does a rank-one eigen-update (secular solve plus Q·W, O(D³), D≈200) and a bisection for μ. This overhead is invisible at 0.09 s/query and can dominate at 3–5 ms/query. S2fT realised 5× of a 13–21× kernel speed-up in its first version for this reason. | Time the evaluator, the optimiser linear algebra and the Python/host glue separately per lane-step. Report k_eff = (t_e+t_o)/(t_e/k+t_o). |
| Parameterisation | VALLEY's sin² map and polar mirror coordinates differ from S2fT's sigmoid. Adam may suffer in either. | Use VALLEY's map for both optimisers. Check loss and gradient parity *in those coordinates*, including at bounds (sin² is stationary there). |
| Start library | VALLEY's refined library is not public (worth 0.07). Our library was refined by Adam. | Hold the library fixed across arms. Report our reimplementation's level next to VALLEY's published one, as a fidelity gap, never as a comparison. |
| Coarse-grid bias | The 10-frequency loss is a different function. Mixing it into SR1 secant pairs corrupts the curvature model. Its optimum is offset from the 50-frequency one, and in valleys with 1e12–1e16 stiffness a tiny offset is expensive. | Keep the pilot at 50 frequencies. Test coarse grids separately, only for rung ranking, with per-fidelity curvature or a reset at each fidelity switch. |
| Numerics near resonances | Reference errors (≤7 % in gradients at saturated points) flip ρ>η accept/reject decisions and SR1 skip decisions. That makes difo look better for reasons of *accuracy*, not speed, or worse because VALLEY's constants were tuned on the reference's noise. | Replay recorded trial sequences through both evaluators. Count flipped accept/reject and skip decisions, and the queries until lanes diverge (2.4). |
| Feasibility at the kink | Deep lanes sit exactly at 3.5 MW, so a 1e-10 difference can flip feasibility. | Rescore every reported incumbent (checkpoints, not only endpoints) with the reference 50-frequency evaluator. Report the reference-infeasible count. |
| Seed chaos | Lanes started a rounding error apart diverge. Pairing by start pairs topologies, not trajectories. | Run at least 2 draws per cell. Calibrate against a same-evaluator different-seed null. Keep topology and optimiser seeds separate. |
| Horizon | VALLEY is a slow starter (−0.07 at 15 min). A 1,200-s screen would reject it, and its rung schedule is defined in queries. | Index the pilot by queries. Never judge VALLEY on a wall-clock prefix of a 4-h schedule. |
| Schedule rescaling (the hidden policy choice) | With k× cheaper queries, the published query schedule ends in 4h/k. "Same allocation" is undefined: does the extra budget go to *depth* (longer finalists) or *breadth* (more lanes)? | Declare the rescaling policy in advance. Test depth and breadth as separate arms (2.3). |
| Tuning asymmetry | VALLEY's constants were tuned on this problem, and VALLEY's Adam row is "best of 24 settings". | Give Adam a declared, equal tuning budget on development topologies only. |

### 2.2 The key simplification: if evaluators agree, swap the evaluator factor for a budget factor

If difo and the reference produce the same accept/reject decisions to within the chaos null, an optimiser's
loss-vs-queries curve does not depend on the evaluator. Speed then reduces to (a) the returns to more queries, which can be
measured cheaply *on difo*, and (b) measured H100 throughput, which converts queries to wall time per optimiser and
evaluator. The full 2×2 grid of {Adam, VALLEY} × {reference, difo} runs at 4 h is then needed only as an *anchor*, not
as the experiment.

### 2.3 The smallest decisive experiment

**Stage 0. Equivalence and throughput (no 4-h runs; a few GPU-hours).**
On 3 development topologies with about 200 deep designs:
- parity of loss and gradient in VALLEY's coordinates;
- feasibility agreement;
- replay of 3 recorded lane trajectories through both evaluators (decision flips, divergence time);
- throughput and overhead profile at batch 4, 12, 24 and 48, on H100.

Output: k_eff for each optimiser. If k_eff for VALLEY-inspired is below about 2, stop. In that case speed cannot matter
until the linear algebra is batched on the GPU, and that engineering result is itself worth one paragraph.

**Stage 1. Returns to queries (all on difo, query-indexed).**
Arms, all with the same library, starts and map:
- V-depth: VALLEY-inspired with the published rungs, finalists continued;
- V-breadth: 4× lanes and donors, rungs scaled;
- A: Adam in the same harness with the same lanes and halving.

Budgets are Q0 (reference 4-h queries on H100, about 1.3e5) and 4Q0 and 8Q0. Record the full curves, so one run per arm
yields every budget for the depth arm.

Use 10 held-out topologies × 2 optimiser seeds. The **anchor** is VALLEY-inspired on the reference at 4 h, on H100, with
the same 10 topologies and 1 draw, to check that L_ref(4 h) matches L_difo(Q0) within the null.

The primary estimate is VALLEY's speed effect at 4 h = L(k_eff·Q0) − L(Q0), with a paired bootstrap over topologies
after averaging draws within each topology. The secondary estimate is the interaction (Adam returns − VALLEY returns)
over the same budget ratio.

**Sample size.** Our 4-h same-method spread is about 0.1 per case, so one draw on 10 topologies gives a 95 % CI half-width
of about 0.06. Detecting δ with 80 % power needs n ≈ (2.8σ_d/δ)² topology-draws: 6 for δ=0.10, 15 for δ=0.06 and 62 for
δ=0.03 (derived, σ_d=0.084). The prior for VALLEY at 4 h is small, about 0.02–0.06: its 120→240 min gain is 0.023 per
doubling, and k_eff is perhaps 3 doublings. So 20 topology-draws can resolve about 0.05. Below that, report an upper bound.
σ_d for *VALLEY-inspired* is unknown: VALLEY's run spread is tight (SEM 0.006 over 50 topologies, all 30 runs between
−0.998 and −0.835), and it may be far below S2fT's. Estimate it from the 2 seeds in Stage 1 before deciding whether to
add topologies. Measure the interaction only if the VALLEY effect is resolved, since an interaction needs about 4× the
sample of a main effect.

**Reading the result** (effect sizes with CIs, not gates):
- *Main result*: VALLEY's 4-h speed effect is resolved and of the order of the official gap between 1st and 2nd place
  (0.02) or larger, the anchor confirms query-equivalence, and the depth/breadth split says where the extra queries go.
  Its time-to-target curve (minutes to reach −0.9) is also a headline: even a null result at 4 h can be a large effect
  at 30–60 min.
- *Demoted to a paragraph*: the effect at 4 h is level with the null and the curves only compress in time. Then the
  finding is "the value of throughput depends on the optimiser and the horizon", backed by our S2fT dose-response.
- *Different paper*: Stage 0 shows accept/reject flips or divergence well beyond the null. Then "accuracy, not speed" is
  the story (2.4).

### 2.4 Accuracy as a separate lever (cheap, CPU)

Measure VALLEY's "3e-8 scatter" at deep VALLEY-like incumbents under both evaluators (±1e-12 probes, as in its §3.5).
If the scatter is much smaller under difo, the roughness rule and part of the SR1 skip logic are compensating for
reference-solver error. That is a clean, publishable mechanism, independent of speed.

### 2.5 The cheapest decisive check for the draft as it stands

Start VALLEY-inspired (difo, 50 frequencies, reference rescoring) from our ten deepest Round-4 endpoints (the ST1
starts, mean −0.686), for 150 min matched to ST1's Adam polish (mean −0.728). If it reaches clearly below −0.82, then
§7's "family limited by power" and "deeper than our family with twice the power" are optimiser artefacts and must be
rewritten before release. If it stalls at the same power-saturated level, the ceiling claim becomes much stronger and
optimiser-independent. Cost: 10 runs on one GPU type, no reference arm needed for the decision.

## 3. Where VALLEY's bottleneck may lie, and what could push it (ranked by expected value per cost)

The query budget is about 48×500 + 24×500 + 12×1k + 6×2k + 4×16k ≈ 1.24e5 (derived), which matches seament's ~137k
official calls. Half the budget goes to **4 finalists**, sequential trust-region steps with one query each. With cheap
queries, the idle resource is parallel capacity in the late phase.

| Rank | Idea (field of origin) | Bottleneck it targets | EV | Cost |
|---|---|---|---|---|
| 1 | **Treat power limits as constraints, not a kinked penalty**: active-set/SQP or BFGS-SQP for non-smooth constraints (Curtis–Mitchell–Overton), smooth barrier/augmented Lagrangian (constrained optimisation) | VALLEY's own stall mode: the radius collapses at kinks. 9/10 of our deepest designs sit at 3.5 MW. | High | Medium; independent of speed |
| 2 | **Use the idle batch in the late phase**: several trial points per finalist per round (a parallel μ/radius grid; accept the best), multi-secant SR1 updates from all trials (parallel trust-region, numerical optimisation) | Sequential one-query steps; GPU under-used with 4 lanes | Medium-high when queries are cheap | Low-medium |
| 3 | **Exact curvature**: periodic HVPs or a full Hessian (≈D HVPs; affordable every few hundred steps on difo) to refresh the eigenbasis instead of relying only on forgetting (Pearlmutter; Hessian-free) | Stale or wrong SR1 curvature in curved valleys; needs difo's accurate gradients | Medium | Medium |
| 4 | **Breadth**: more lanes and donors, ASHA/Hyperband brackets, a later first cut (hyperparameter optimisation) | Chaos means many descents beat one; library-limited | Medium | Low (configuration), but capped by start quality |
| 5 | **Perturbed restarts / basin hopping of finalists** (chemical physics). VALLEY's own offline records used them; our atlas finds 7.5 basins per topology, with the deepest holding about a third of runs | Finalists stuck in the wrong basin | Medium at 4 h, high offline | Low |
| 6 | **Offline library refinement with difo** (warm starts: VALLEY 0.58, refinement 0.07) | Start quality | Medium for competitions, low novelty | Low |
| 7 | Batched GPU eigen-update, or a compact L-SR1 | Amdahl overhead once evaluation is cheap | Conditional on Stage 0 | Low-medium (engineering) |
| 8 | Coarse grids for rung ranking only (multi-fidelity) | Early rung cost | Low: our 4-h gain faded; VALLEY's early phase is descent, not screening | Low |
| 9 | Learning-curve extrapolation for halving (freeze-thaw) | Halving decisions | Low: VALLEY reports that early value barely predicts final | Medium |

A physics check that comes before any of these: **rescore deep endpoints, ours and any public VALLEY designs, on a dense
frequency grid** (for example 500 points). Narrow optical-spring features can fall between the 50 official frequencies. If
deep losses rise markedly on a dense grid, every team is partly optimising the grid. That matters for the −1.32 record
claims, and it is cheap.

## 4. Manuscript

**Framing.** "What limits search in differentiable detector design: start, step, throughput and power". It is a
competition-entry record plus post-hoc measurements, scoped to one design family. Keep the official result and the
submitted report frozen and cited (Codabench #629, rank 13/110, −0.418). Every post-hoc number gets a "post-deadline,
not competition-valid (own simulator)" label.

**Length.** About 10 pages of main text, 6 figures and 3 tables, with an unlimited appendix.

| Section | Main / appendix | Writable now? |
|---|---|---|
| 1 Intro with 4–5 scoped contributions | main | yes |
| 2 Task and related work (§1.3 list; VALLEY as the winner and the closest optimiser work) | main | yes |
| 3 Submitted method and official result (frozen; checkpoint figure) | main | yes (reuse F3/F4) |
| 4 Why transfer works: resonance locks (F2) and how they relate to VALLEY's arrival observation | main | yes |
| 5 Exact fast simulation: one paragraph plus a throughput/accuracy table citing difo; the reference-accuracy defect | main | yes |
| 6 Throughput by optimiser: the S2fT dose-response (5×, 13×, about 24×) **and** the VALLEY-inspired pilot (curves against queries and wall time, cost split) | main | S2fT part yes; pilot after Stage 1 |
| 7 Deep-design physics, power limits, instability; the ceiling claim only after 2.5 | main | after 2.5 |
| 8 Negative results table (each with optimiser and horizon) | main (table) | yes |
| 9 Statistics and limitations (noise calibration, upper-bound checkpoints, clusters) | main, short | yes |
| A Coarse-first; B GraviTune bands and vacuum defect; C per-topology tables; D compute ledger; E VALLEY-inspired implementation details and fidelity gap | appendix | mostly yes |

**Risks.**
- *Embargo.* VALLEY (posted Dec 8) publishes the official results, including other teams' scores. That does **not**
  establish that the SPRIND embargo has lifted for us. Our draft still has `\embargotrue`. Get the lift in writing
  before release, including permission to name asuka/wzyfromhust.
- *Attribution.* Always write "VALLEY-inspired (our reimplementation of §3 of arXiv:2612.12932v1)", list every
  difference and unknown (library, unpublished details, constants), and report our fidelity gap to VALLEY's published
  numbers. Never write "VALLEY + difo improves VALLEY". Consider asking the author for code or the library, and offering a
  pre-release read. That contact is outward-facing, so it is the owner's decision.
- *Comparisons to a reimplementation* are evidence about *our* implementation. A weak VALLEY-inspired result must not be
  read as a statement about VALLEY.
- *Horizon calibration.* Every claim names its clock (H100 vs A100, compile charged or not) and horizon. 1,200-s screens
  do not apply to VALLEY-type methods.
- *Rules.* The competition forbade alternative simulators. Post-hoc throughput results say nothing about rank.
- *Double publication with the difo preprint/CPC submission.* Cite it; do not restate its benchmarks.
- *Registry hygiene.* The arXiv text says "13 times" on Round 3 (registry: 13.1×, −0.581). The Oct 17 note reports a
  different, earlier ~5× rerun (−0.497). Present both as a dose-response with their code versions, or name the one used.

## 5. Verified references

The bibliographic details were confirmed on 2026-12-11 against arXiv, publisher or official proceedings pages found by
web search: title, authors, venue, year and identifier. Full texts were not read. VALLEY was checked from its arXiv source bundle
in `related/`. It is not yet indexed by web search.

1. S. Ament. VALLEY: Saddle-Free Quasi-Newton Search for Gravitational-Wave Detector Design. arXiv:2612.12932v1 (2026).
2. M. Krenn, Y. Drori, R. X. Adhikari. Digital discovery of interferometric gravitational wave detectors. Phys. Rev. X 15, 021012 (2025). arXiv:2312.04258.
3. C. Ruiz-Gonzalez, S. Arlt, S. Lehner, A. Berzins, Y. Drori, R. X. Adhikari, J. Brandstetter, M. Krenn. Neural surrogates for designing gravitational wave detectors. arXiv:2511.19364 (2025).
4. J. W. Richardson, S. Pandey, E. Bytyqi, T. Edo, R. X. Adhikari. Optimizing gravitational-wave detector design for squeezed light. Phys. Rev. D 105, 102002 (2022). arXiv:2201.09482.
5. M. Krenn, M. Malik, R. Fickler, R. Lapkiewicz, A. Zeilinger. Automated search for new quantum experiments. Phys. Rev. Lett. (2016). arXiv:1509.02749. *The article number 116, 090405 could not be confirmed; check it at APS before use.*
6. S. Molesky, Z. Lin, A. Y. Piggott, W. Jin, J. Vučković, A. W. Rodriguez. Inverse design in nanophotonics. Nature Photonics 12, 659–670 (2018). arXiv:1801.06715.
7. J. S. Jensen, O. Sigmund. Topology optimization for nano-photonics. Laser Photonics Rev. 5(2), 308–321 (2011).
8. C. M. Lalau-Keraly, S. Bhargava, O. D. Miller, E. Yablonovitch. Adjoint shape optimization applied to electromagnetic design. Opt. Express 21(18), 21693–21701 (2013).
9. T. W. Hughes, M. Minkov, I. A. D. Williamson, S. Fan. Adjoint method and inverse design for nonlinear nanophotonic devices. ACS Photonics 5, 4781–4787 (2018). arXiv:1811.01255.
10. M. Minkov, I. A. D. Williamson, L. C. Andreani, D. Gerace, B. Lou, A. Y. Song, T. W. Hughes, S. Fan. Inverse design of photonic crystals through automatic differentiation. ACS Photonics 7(7), 1729–1741 (2020). arXiv:2003.00379.
11. Y. N. Dauphin, R. Pascanu, C. Gulcehre, K. Cho, S. Ganguli, Y. Bengio. Identifying and attacking the saddle point problem in high-dimensional non-convex optimization. NeurIPS 27 (2014). arXiv:1406.2572.
12. B. A. Pearlmutter. Fast exact multiplication by the Hessian. Neural Computation 6(1), 147–160 (1994).
13. J. Martens. Deep learning via Hessian-free optimization. ICML 2010, 735–742.
14. A. S. Lewis, M. L. Overton. Nonsmooth optimization via quasi-Newton methods. Math. Program. 141, 135–163 (2013).
15. F. E. Curtis, T. Mitchell, M. L. Overton. A BFGS-SQP method for nonsmooth, nonconvex, constrained optimization and its evaluation using relative minimization profiles. Optim. Methods Softw. 32(1), 148–181 (2017).
16. N. M. Alexandrov, J. E. Dennis, R. M. Lewis, V. Torczon. A trust-region framework for managing the use of approximation models in optimization. Structural Optimization 15, 16–23 (1998).
17. J. W. Bandler, R. M. Biernacki, S. H. Chen, P. A. Grobelny, R. H. Hemmers. Space mapping technique for electromagnetic optimization. IEEE Trans. Microw. Theory Tech. 42(12), 2536–2544 (1994).
18. B. Peherstorfer, K. Willcox, M. Gunzburger. Survey of multifidelity methods in uncertainty propagation, inference, and optimization. SIAM Review 60(3), 550–591 (2018).
19. K. Kandasamy, G. Dasarathy, J. Schneider, B. Póczos. Multi-fidelity Bayesian optimisation with continuous approximations. ICML 2017, PMLR 70:1799–1808. arXiv:1703.06240.
20. L. Li, K. Jamieson, A. Rostamizadeh, E. Gonina, J. Ben-Tzur, M. Hardt, B. Recht, A. Talwalkar. A system for massively parallel hyperparameter tuning. MLSys 2020, 230–246. arXiv:1810.05934.
21. M. Jaderberg et al. Population based training of neural networks. arXiv:1711.09846 (2017).
22. T. Domhan, J. T. Springenberg, F. Hutter. Speeding up automatic hyperparameter optimization of deep neural networks by extrapolation of learning curves. IJCAI 2015, 3460–3467.
23. K. Swersky, J. Snoek, R. P. Adams. Freeze-thaw Bayesian optimization. arXiv:1406.3896 (2014).
24. M. Feurer, J. T. Springenberg, F. Hutter. Initializing Bayesian hyperparameter optimization via meta-learning. AAAI 2015, 1128–1135.
25. D. J. Wales, J. P. K. Doye. Global optimization by basin-hopping and the lowest energy structures of Lennard-Jones clusters containing up to 110 atoms. J. Phys. Chem. A 101, 5111–5116 (1997).
26. L. Metz, C. D. Freeman, S. S. Schoenholz, T. Kachman. Gradients are not all you need. arXiv:2111.05803 (2021).
27. J. J. Moré, S. M. Wild. Benchmarking derivative-free optimization algorithms. SIAM J. Optim. 20(1) (2009), doi:10.1137/080724083.
28. N. Hansen, A. Auger, R. Ros, O. Mersmann, T. Tušar, D. Brockhoff. COCO: a platform for comparing continuous optimizers in a black-box setting. Optim. Methods Softw. 36(1), 114–144 (2021). arXiv:1603.08785.

Already in our bib and not re-checked here: Kingma & Ba; Jamieson & Talwalkar; Li et al. (Hyperband); Differometor;
dfbench; Finesse 3; Pykat; GraviTune; Kimble et al.; Buonanno & Chen; Mizuno; Adhikari et al. (Voyager). The SR1,
trust-region and secular-equation classics (Conn–Gould–Toint, Byrd–Khalfan–Schnabel, Bunch–Nielsen–Sorensen,
Gu–Eisenstat, Nocedal–Wright) should be cited through VALLEY's bibliography and checked before use.
