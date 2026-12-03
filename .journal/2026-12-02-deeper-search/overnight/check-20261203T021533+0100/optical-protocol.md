# Fixed-power arm tuning diagnostic

Use c2, c8 recovery and c9 stock-scored starts from the amended blind panel.
Compare the original feasible power to a matched 1% reduction of every laser.
At each power level, hold all other coordinates fixed and stock-score the center
and symmetric offsets of ±0.0001 degrees along the unit common and differential
end-mirror tuning directions. This gives five probes per level and 30 total.
If an offset exceeds the native tuning bounds, fail that case instead of clipping.
Retain input hashes, actual designs, all cap utilizations, stock loss, complex
transfer and the log noise-to-transfer spectrum. Charge each call to the existing
paired optical and stock probe (30 stock objective calls and 30 auxiliary optical
simulations). Optimize nothing.

Headroom is implicated only if a capped neighbor becomes feasible with lower power
and improves on its matching reduced-power center. A gain at nominal power with
cap slack demonstrates a feasible tuning move at that scale. Compare response
conditioning via the two singular values of the relative complex-transfer Jacobian
(real and imaginary parts stacked). A small singular value or strongly unequal
column norms can limit simultaneous tuning even with cap slack. These tests are
local to the frozen chart and radius, and cannot rank wide searches or endpoints.
