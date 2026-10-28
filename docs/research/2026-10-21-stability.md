# Are the deep UIFO designs dynamically stable? (2026-10-21)

Question: the depth of our 3×3 UIFO designs is optomechanical gain at the power caps
([mechanism analysis](2026-10-20-mechanism-analysis.md)). Frequency-domain simulators (differometor,
Finesse) return steady-state transfer functions and never ask whether the coupled light–mirror system
has unstable poles. Are the designs stable as is, stabilisable by simple local control, or not?

Code: `lab/stability/` (`kmatrix.py` K(s) extraction, `nyquist.py` count and growth rate,
`textbook.py` independent Fabry–Pérot model, `validate.py`, `designs.py`, `control_cost.py`,
`report.py`); tests `lab/tests/test_stability.py`. Raw: `.journal/day-review-20261011/fused2/data/
stability-20261021/` (`validation.json`, `<set>.<shard>.jsonl` one row per design, `control_cost.jsonl`,
`logs/`). CPU only, no cluster, nothing committed.

<!-- RESULTS -->

## Method

**Coupling matrix.** differometor's signal system holds, per suspended mass, a force row F and a
displacement row z (fields → F by radiation pressure, F → z by the susceptibility, z → fields by phase
modulation). Eliminating every optical variable by a Schur complement leaves
S(f) = [[I, X], [E, I]] with det S = det(I − E X). With E = s₁·χ_free (s₁ = −1 in differometor's
scaling), K = s₁ X is the physical force-per-displacement matrix of the rigid optics, in N/m, with
F = K z; K(0) < 0 is a restoring optical spring. The solve uses differometor's own matrix (including
its sideband conjugation rules), sparse LU with one refinement step (relative residual ≤ 2e-11 on deep
designs) and the carrier refined to ≤ 1e-13.

**Mechanics.** Each mass is a pendulum χᵢ(s) = 1/(mᵢ(s² + ω_p s/Q + ω_p²)), f_p = 1 Hz, Q = 1e4
(differometor's free mass is the f_p → 0 limit, which leaves free-mass poles exactly on the axis).
Closed-loop poles are the zeros of P(s) = det(χ(s)⁻¹ − K(s)).

**Count (argument principle on a vertical line).** P is analytic for Re s ≥ 0 (rigid passive optics
are stable) and ~ Πm s²ⁿ at infinity. With P̃ = det(I − χK)·Πᵢ(s² + γs + ω_p²)/(s + a)², which has the
closed-loop poles as zeros and no near-axis pendulum poles, the number of poles with Re s > σ is

  Z(σ) = −(1/π) Δ_{f = 0…∞} arg P̃(σ + 2πif),

using P(s̄) = P̄(s). The phase is unwrapped on a log grid (1500 points to the frequency where the
loop gain bound falls below 1e-3, up to 3e7 Hz for deep designs) plus a dense band around f_p,
refined by bisection wherever a phase step exceeds 0.3 rad or |P̃| jumps, and repeated on a doubled,
offset grid until two counts agree (guards against 2π aliasing). The verdict uses σ₀ = 0.01 s⁻¹:
instabilities slower than a 100 s e-fold are ignored (they are below the pendulum-damping scale and
numerically unresolvable against Q = 1e4 resonances). P̃(σ₀) < 0 flags an odd number of real unstable
roots: a static, negative-rigidity instability; the rest come in complex pairs (anti-damping).

**Growth rate.** K is continued analytically to complex s (the lower-sideband blocks, conj F(f) on
the real axis, continue as conj F(f̄)); the largest growth rate is the largest σ with Z(σ) > 0
(bisection to a factor 1.3). Z(σ) at σ = 0.1, 1, 10, 100, 1e3, 1e4 s⁻¹ gives the growth spectrum.

**Attribution.** Coupled masses are those whose loop gain |χᵢ|·‖Kᵢ,:‖ exceeds 1e-3 anywhere off the
pendulum resonance; uncoupled masses are plain damped pendulums. For the ten strongest, the count is
repeated with that mass made rigid; for groups, with all light (10 g) or all heavy (≥ 1 kg) masses rigid.

**Local control.** (a) a critically damped local position loop on every coupled mass,
χ_c = 1/(m(s² + 2ω_c s + ω_c²)), bandwidth f_c ∈ {1, 10, 100, 1e3, 1e4, 1e5} Hz; (b) velocity damping only
at rates 2π·{1 … 1e5} s⁻¹ on top of the pendulum. The sensitivity cost of (a) is the differometor loss
re-scored with χ_c in place of the free mass for every mass (`control_cost.py`; sensor noise not
modelled, so it is a lower bound).

## Validation

<!-- VALIDATION -->
