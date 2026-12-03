# December 2 optical diagnostic readout

The stock CPU scorer reproduced the two archived feasible control losses within 0.000008. The signed individual strain contributions reproduced the stock complex detector signal within 7e-12 relative error across both controls. CPU environment: dfbench 0.3.3, differometor 0.0.5, JAX/JAXLIB 0.9.0.1, float64. [Direct detector control](response-r3-c1-s2.json) · [Balanced homodyne control](response-r3-c3-s2.json)

## Previously locked DX1 templates

The selected c2, c8 and c9 rows all exceeded the hard-side 3.5 MW cap on the stock scorer. On each row the weaker designated arm was at least 87.8% of the stronger arm's transfer norm. Their combined complex transfer was at least 99.7% of the sum of those norms, with the other strain sources contributing less than 0.015% of the two-arm sum norm. This diagnostic found little cancellation on these three rows. It leaves absolute signal coupling, signal-referred noise, and the feasible region as relevant axes. [Frozen row rule](dx1-response-protocol.md) · [c2](dx1-response-c2.json) · [c8](dx1-response-c8.json) · [c9](dx1-response-c9.json)

A same-topology stock check rescaled all c2 template lasers to 33.65% of their original powers so the most restrictive cap, soft-side power, had a 0.1% margin. The template became feasible at +1.177. A retained feasible c2 final independently scored −0.719 and had roughly 34 times the full-grid complex detector transfer norm. The two designs have different optical paths, so the transfer ratio cannot attribute the loss gap to a single component or distinguish shot noise and optomechanical effects. [Exact inputs and cap receipt](c2-cap-diagnostic.json)

The next mechanism to test on these constructions is absolute full-grid response and quantum noise under all native caps, with separate carrier locks and detector transduction measurements. Use a matched ordinary continuation and a sequential correction control. Keep the unbudgeted diagnostic separate from any policy tested under the scored clock.

## Joint tuning positive control

Each fitter charged 64 stock response and objective measurements. The joint and sequential methods both failed the preregistered recovery rule. Neither found any feasible c1 probe after the prescribed perturbation. All c3 probes were feasible, but both fitters left the normalized response error near 1.0, with best feasible losses of +3.125 joint and +2.504 sequential against the known reference at −0.672. The change to a fixed three-tuning chart was too narrow or poorly conditioned for this recovery test. Endpoint signal decomposition remains calibrated. A follow-up should establish a feasible small-perturbation continuation and verify active coordinate sensitivity before attempting blind synthesis. [Test protocol](response-fit-protocol.md) · [c1 probes](fit-r3-c1-s2.json) · [c3 probes](fit-r3-c3-s2.json)
