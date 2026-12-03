# December 3 fixed-power tuning diagnostic

The frozen template starts gave feasible stock-loss improvements on c2 and c8 at
nominal power. Cutting laser power by 1% admitted no extra neighbor at 0.0001°.
C8 and c9 stayed ill-conditioned when the radius was halved. This supports
near-collinearity between the two complex-transfer response directions at the
measured scales, with a much weaker second singular direction. C2 is a
better-conditioned control. [Protocol](optical-protocol.md) · [Half-radius check](optical-half-step.md)

| Template start | Nominal limiting group and utilization | Feasible neighbors nominal / reduced | Best feasible move, nominal Δ loss | Condition ratio at 0.0001° / 0.00005° |
|---|---|---:|---|---:|
| c2 | Soft, 99.90% | 2/4 · 2/4 | + differential, −0.02274 | 3.27 / 3.43 |
| c8 recovery | Detector, 94.13% | 4/4 · 4/4 | − differential, −0.00765 | 53.96 / 54.12 |
| c9 | Hard, 99.90% | 4/4 · 4/4 | Center, 0.00000 | 296.34 / 317.93 |

The two out-of-cap c2 moves breached the soft limit at both power levels. At c8
and c9 all four tested moves fit under the caps even at nominal power. The
half-radius blocks reproduced every nominal center exactly. At half radius c2's
positive differential move improved loss by 0.01656, c8's negative differential
move improved by 0.00388, and all four c9 moves raised loss. Reducing the radius
did not make c8 or c9 well-conditioned. The perturbations cover only two tuning
coordinates and two small scales. They leave larger moves, other controls and
global feasible optima unresolved.

The exact vectors, relative cap utilizations, complex spectra and log
noise-to-transfer ratios are retained in six JSON receipts. Inputs bind to
frozen template and start-result hashes. All calculations ran in float64 on CPU
with dfbench 0.3.3, differometor 0.0.5 and JAX/JAXLIB 0.9.0.1. The first six blocks
used 30 stock calls and 30 auxiliary optical simulations (48.88 s summed case
time). The nominal half-radius check used 15 calls and 15 auxiliary simulations
(34.69 s summed case time). Both totals include case setup and exclude interpreter
startup. There were zero optimization updates and zero new GPU allocations.

[Full radius c2](optical-c2.json) · [c8](optical-c8.json) · [c9](optical-c9.json)  
[Half radius c2](half-c2.json) · [c8](half-c8.json) · [c9](half-c9.json)
