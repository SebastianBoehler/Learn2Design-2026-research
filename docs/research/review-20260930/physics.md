# Scientific-discovery and optical-physics review — 2026-09-30

Independent professor-level review perspective; no impersonation or endorsement by Mario Krenn. The decision-changing result is that Q's small directional derivative checks were correct while its first large, dense trial steps consistently failed. The measured endpoint power regimes also vary enough to reject a universal "increase all input power" or "all good designs are pinned by the same power constraint" explanation.

This review analyzes existing measured evidence and mathematical semantics. It does not evaluate an Objective, train a model, inspect cloud resources, change implementation, or infer hidden-test/H100 performance. Git-history conclusions belong to the separate systems review.

## Scope and reproducibility

- Recomputed all 12 complete NIGHT-REFINE-001 endpoints directly from timely, finite, feasible members of raw `curve.json`; exact equality with retained result loss in 12/12. All 12 final archive losses equal those endpoints.
- Independently read all 80 Q trial states, derivatives and power-utilization arrays, checking operator artifact hashes; recomputed actual and predicted gains from arrays. Scalar derivative dot-product roundoff differs from recorded values by at most 2.8e-17.
- Read 24 complete Sunday/fresh S/H/U/F/A curves on four reused topology cases. A0, A5 and case-1 H remain provisional under their existing receipts. Case-1 H has no captured physical endpoint in its retained pre-evaluation record.
- Endpoint physical captures for S/H use the Sunday context only after exact base-hash and public-bound agreement. Captured endpoint sensitivity loss equals the scored loss with zero penalty; artifact hashes are checked. Matching a scalar loss identifies the recorded capture but does not recover an unrecorded noise spectrum or complete continuation lineage.

Derived receipts with raw paths, source hashes, assignment identities and artifact hashes:
[night physical profile](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/run_data/review-20260930/physics/night-physical-profile.json), [Sunday/fresh physical profile](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/run_data/review-20260930/physics/sunday-fresh-physical-profile.json), [source/literature receipt](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/run_data/review-20260930/physics/source-literature-receipt.json).
Reproduce with `.venv/bin/python -m lab.analysis.review_physics_20260930`, `...review_physics_20260930_sunday`, `...review_physics_20260930_sources`, and `...review_physics_20260930_plots`. These scripts read retained arrays and source files only.

## 1. Correct first derivatives did not validate the finite trial

Q minimizes a local linear model of sensitivity loss while representing only the four currently largest normalized power constraints. The LP bounds each logit coordinate independently: `|delta_i| <= r`. Frozen night source bundle `run_data/night-refine/prepared-eeae3efecbc5/source.tar.gz` contains `coupled.py`, `geometry.py` and `sunday_power/tangent_geometry.py` byte-identical to the inspected current files. Its recorded source identity starts `eeae3efecbc5`.

The mathematical source for the recorded response ratio is [coupled.py](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/lab/night_refine/coupled.py:143): with sensitivity loss `s`, derivative `g`, and trial displacement `delta`,

\[
 m(\delta)=s(x)+g^T\delta,\qquad
 \Delta_{\rm predicted}=-g^T\delta,\qquad
 \Delta_{\rm actual}=s(x)-s(x+\delta),\qquad
 \rho=\frac{\Delta_{\rm actual}}{\Delta_{\rm predicted}}.
\]

Thus negative rho means the model predicted improvement but the actual sensitivity loss worsened. This is a measured sensitivity response; it is not a gain percentage or a model-fit score for the full penalized objective.

[geometry.py](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/lab/night_refine/geometry.py:25) checks the same direction at `x +/- 1e-4 v`, where `||v||_infinity=1`. Agreement of `s(x+epsilon v)-s(x-epsilon v)` with `2 epsilon g^T v` tests a first derivative around the base. It places no bound on curvature at `r=0.02` (200 times the one-sided check scale), nor at `r=0.005` (50 times). When smooth, the untested remainder is governed by `delta^T H delta/2`; power max/min branches can also change along the segment.

| Logit radius | Trials | Feasible | Accepted | Median rho | Median L2 step | Median coordinates at ≥99% radius | Median maximum tuning change | Median maximum length change |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.0200000 | 20 | 12 | 0 | −4.937 | 0.27388 | 187.5 | 3.540° | 5.655 m |
| 0.0050000 | 20 | 19 | 0 | −2.290 | 0.06853 | 187.5 | 0.885° | 1.413 m |
| 0.0018750 | 2 | 2 | 2 | 0.419 | 0.02571 | 188.0 | 0.328° | 1.311 m |
| 0.0012500 | 25 | 25 | 14 | 0.144 | 0.01723 | 190.0 | 0.221° | 0.361 m |
| 0.0003125 | 13 | 13 | 12 | 0.639 | 0.00426 | 186.0 | 0.056° | 0.084 m |

All 80 derivative checks passed. The 40 first-radius/first-shrink trials accepted none despite 31 being feasible. A box-constrained LP commonly selects a dense corner: roughly 188 coordinates at their bounds imply total logit movement around `r sqrt(188)`. The actual vectors confirm that scale. Physical changes above were computed exactly from retained before/after states via `p=a+(b-a)sigmoid(x)`; they are not assumed proportional to logit radius. Different episodes have different base states and physical ranges.

Of nine infeasible Q trials, seven violated only power constraints omitted from the four modeled ones; two violated both omitted and modeled constraints; none violated modeled constraints alone. This directly identifies a limitation of the recorded local constraint model. It does not establish that this limitation caused the final S/Q endpoint difference.

![Q measured trial diagnostics](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/run_data/review-20260930/physics/q-geometry.png)

**Interpretation:** finite-step geometry and incomplete constraint coverage explain many rejected Q proposals more directly than a bad derivative. Radii are conditionally shrunk inside sequential episodes, so later acceptance is not a randomized demonstration that a specific smaller radius improves a complete four-hour policy. No same-parent S continuation was saved for each Q episode; full endpoint differences also include earlier basin choices and elapsed evaluation time.

## 2. Power is coherent, branch dependent, and coupled to noise

Source-level mathematical inference: the inspected Differometor laser field is proportional to `sqrt(P) exp(i phi)`, and the fixed carrier optical network solves a linear system. For fixed optical geometry and an invertible carrier matrix, `e=G a`, so an individual field-port power has the form

\[
 P_j=|g_j^T a|^2=a^\dagger H_j a,\quad H_j\succeq0.
\]

Coherent cross terms mean increasing one source can increase one port and decrease another. There is useful partial structure in complex source amplitudes, but the full benchmark objective is not a convex quadratic: the sideband/optomechanical solve depends on carrier fields and the sensitivity ratio depends on signal and noise.

The actual grouped power semantics narrow the convexity claim further. `calculate_powers` takes maxima of port powers on each side of a component, then reports `hard=max(sideA,sideB)` and `soft=min(sideA,sideB)`; isolator powers enter the soft group. A hard bound is an intersection of port-wise quadratic inequalities. A soft minimum bound accepts side A **or** side B and therefore represents a union of branches, which need not be convex. Explicitly, the joint region is `{qA<=hard, qB<=hard} intersect ({qA<=soft} union {qB<=soft})`. A fixed selected-side problem can have quadratic structure; the whole soft-feasible region cannot be called convex from linear optics alone. This is a statement about what the formula permits, not proof that a particular retained topology's amplitude-feasible set is nonconvex.

Inspected source: [laser field](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/.venv/lib/python3.12/site-packages/differometor/components.py:256), [carrier/sideband solves](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/.venv/lib/python3.12/site-packages/differometor/simulate.py:280), [power grouping](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/.venv/lib/python3.12/site-packages/differometor/utils.py:126). These are locally installed Differometor 0.0.5 / dfbench 0.3.3 semantics, not a byte-for-byte replay of each remote simulator runtime; the receipt records all inspected file hashes. Raw aux reports grouped powers, not all ports or which side supplies a minimum; side-switching as the cause of a particular rejected Q trial remains unmeasured.

The public challenge Objective is the authority. Its aux permits power/sensitivity diagnostics; these equations do not authorize reading private transfer matrices inside an uploaded policy or constructing an unlogged evaluator. The current upstream reference is pinned by the parent review at commit `64781a778ba546f83104c3692c343b16feb7eaf1`.

## 3. The retained endpoints contradict one universal power bottleneck

| Night case/method | Endpoint loss | Input source power sum (W) | Hard max / limit | Soft max / limit | Detector max / limit |
|---|---:|---:|---:|---:|---:|
| N1 / S | 0.194079 | 273.61 | 0.8323 | 0.9468 | 0.3956 |
| N1 / P | 0.183624 | 67.87 | 0.8648 | 0.9976 | 0.0738 |
| N1 / Q | 0.184480 | 267.12 | 0.9978 | 0.9901 | 0.3768 |
| N2 / S | −0.060111 | 129.39 | 0.9940 | 0.0628 | 0.9870 |
| N2 / P | −0.030061 | 230.60 | 0.9976 | 0.0603 | 0.9874 |
| N2 / Q | 0.207845 | 339.46 | 0.9987 | 0.0680 | 0.8558 |

N1/P used roughly one-quarter the total source power of N1/S and achieved a better endpoint. N2/Q used 2.62 times N2/S's input power and achieved a worse endpoint. These are different optimized designs; they reject an unconditional across-design power heuristic, not the partial derivative of power at a fixed design. The N1/S archived point has no constraint above 0.99, while other cases approach hard+detector or hard+soft limits. A near-active constraint identifies local headroom at that point; it does not prove why the search failed to reach a different basin.

![Night endpoint constraint regimes](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/run_data/review-20260930/physics/night-endpoints.png)

The validated reused Sunday case 2 endpoints are S `0.181263`, H `−0.158381`, A repeat 0 `−0.014090`, and A repeat 1 `0.185431`. H's hard/soft/detector utilization is `0.9967/0.9928/0.5328`, compared with A repeat 1's `0.9924/0.2130/0.9580`. This is evidence of attainable stronger designs and seed-dependent outcome/regime changes. It is not a matched proof that A's power-only child generated the strong point or that one particular optical component explains H's advantage.

![Sunday case 2 variability](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/run_data/review-20260930/physics/sunday-case2.png)

At a feasible zero-penalty point the implementation uses mean `log10(candidate strain/reference strain)` over benchmark frequencies. `10^loss` is the geometric mean strain ratio; `10^(loss_new-loss_old)` is a multiplicative change in that geometric mean. A negative loss is valid and is not a violation of a fundamental quantum bound. It does not establish an astrophysical detection-volume gain, because the benchmark's frequency weights are not an astrophysical population integral. Source: [loss implementation](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/.venv/lib/python3.12/site-packages/dfbench/problems/base_problem.py:243).

## 4. Boundary occupancy is property-specific evidence

Last-hour periodic native eight-chain snapshots show near-bound occupancy (`u<0.001` or `u>0.999`) of approximately 76–89% for lengths, 62–75% for reflectivities, and 58–81% for tuning. N1 masses are predominantly at the high boundary (76–92%), while source-power occupancy and squeezing properties vary materially. Low reflectivity or near-zero source power can encode an effective optical path choice; high mass has a different physical meaning. A pooled "saturation fraction" hides these distinctions.

[Measured low/high property figure](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/run_data/review-20260930/physics/property-boundaries.png). It reports snapshot averages, not endpoint labels or uniform-time/population samples. Small sigmoid derivatives alone do not prove Adam stalled, because its moment normalization affects the actual update.

Nor can every angle simply be wrapped by the same period. Reflection uses `phase=2 radians(tuning) n (1+f/F0) cos(alpha)`. For normal incidence in vacuum, a 180° tuning shift is carrier-periodic but leaves a sideband residual `2 pi f/F0`; at 5 kHz and the installed 1064 nm wavelength this is only 1.12e-10 radians. This establishes a near symmetry rather than evidence of meaningful harm from wrapping. At 45° incidence, the reflection carrier period is instead `180/cos(45°)` degrees. A useful periodic chart must check the complete component coefficients and aliases rather than pool all `tuning` properties. Source: [surface phase](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/.venv/lib/python3.12/site-packages/differometor/components.py:1188), [reflection coefficient](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/.venv/lib/python3.12/site-packages/differometor/components.py:1246).

## 5. Primary literature: what transfers and what does not

All papers below were opened in their full published PDF, author PDF, or publisher full-text; summaries are not based solely on search snippets. Literature facts are separate from our experimental evidence.

| Primary source | Mechanism worth transferring | Limit for this repository |
|---|---|---|
| [Krenn, Drori & Adhikari, *PRX* 15, 021012 (2025)](https://journals.aps.org/prx/pdf/10.1103/PhysRevX.15.021012) | Large parallel multistart optimization followed by optical simplification and explicit response/noise analysis produced interpretable GW-detector concepts. Radiation-pressure and transfer-quadrature comparisons supported mechanism claims. | Their roughly 1.5 million CPU hours, topology simplification, changed length assumptions and detector-specific objectives do not transfer as a four-hour challenge advantage. Our scalar jumps establish optimization gains; they do not establish a new physical mechanism. |
| [Kimble et al., *PRD* 65, 022002; full author paper](https://arxiv.org/pdf/gr-qc/0008026) | Eq. 27 has conventional noise `S_h = h_SQL²(1/K+K)/2`, with power entering K. Shot noise and radiation-pressure noise compete; frequency-dependent quadrature readout can change that tradeoff. | This formula is for the paper's specified interferometer and approximations. It supports a reason to co-tune power/phase/readout; it is not an exact expression for every UIFO graph or proof of a recorded endpoint's bottleneck. [Publisher record](https://journals.aps.org/prd/abstract/10.1103/PhysRevD.65.022002). |
| [Krenn et al., *PRX* 11, 031044 (2021)](https://journals.aps.org/prx/pdf/10.1103/PhysRevX.11.031044) | THESEUS combined an explicit graph objective with sparsity, weak-edge removal and reoptimization to expose understandable quantum-optical concepts. | Photon-pair perfect-matching algebra is not the arbitrary GW sideband solve. With fixed challenge topology, effective path choices can be inspected through allowed parameters, but deleting graph edges is not an authorized policy operation. |
| [Dory et al., *Nature Communications* 10, 3309 (2019)](https://www.nature.com/articles/s41467-019-11343-1) | Experimental diamond photonics shows how constraints and symmetry delimit reachable performance. Symmetric couplers have a 50% directional bound; fabricated spectra, polarization scans and repeated devices tested the designed mechanism. | The numerical 50% bound belongs to that geometry, not UIFO. Transfer the discipline of identifying the relevant symmetry, enforcing real constraints and testing response across conditions—not a borrowed numerical limit. |
| [Ruiz-Gonzalez et al., SPROUT preprint (2025)](https://arxiv.org/html/2511.19364v1), [authors' code](https://github.com/artificial-scientist-lab/SPROUT) | Active learning predicts sensitivity and optical powers separately and verifies proposed designs with Finesse before retraining. The public repository describes million-sample rounds and its generation/train/design/verify split. | The retrieved record and code cite an arXiv preprint; peer-reviewed publication was not verified. Offline model/data generation and a CPU finite-difference comparator do not prove a benefit against our GPU autodiff, legal dataset access and charged wall-clock budget. |

## 6. Smallest checks that would change the scientific decision

1. **Existing-data follow-up:** preserve before/after physical states and fork/source identities around the largest loss changes, then inspect effective paths and recorded power regimes. If no signal/noise frequency arrays exist, state that missing evidence instead of labeling the jump a new optical effect.
2. **Future controlled Q check:** branch from exactly the same admitted parent, keep the total evaluation allowance fixed, and compare dense versus physically scaled or sparse moves plus complete power-constraint validation. Record all true calls, time, rejected gains and same-parent continuation endpoints. This separates local-model validity from four-hour policy value; the present observations justify the question, not a winner.
3. **Future source-power check:** at fixed geometry, separately perturb one coherent input amplitude/phase and compare with jointly reoptimized geometry. Retain all grouped constraints and frequency response where the public interface permits it. This distinguishes interference, power limitation and basin changes; uniform source-power scaling across different endpoint designs cannot do so.
4. **Mechanism claim threshold:** an optical breakthrough needs a concrete topology/path interpretation, a physical response/noise comparison and an ablation that removes the proposed effect while preserving other choices. A repeatable algorithmic breakthrough additionally needs full-budget multi-seed evidence on fresh topology cases. Literature supports these distinct checks; it cannot supply our missing counterfactuals.

These are proposals only. The present authorized work added analysis scripts, derived receipts, figures and this report; it ran no new experiment. Fresh cases in the night panel are filtered to one through eight power coordinates and share one optimizer seed per case. Sunday cases are reused, three records remain provisional, and no observation here establishes universal generalization or authorizes replacing the current submission.
