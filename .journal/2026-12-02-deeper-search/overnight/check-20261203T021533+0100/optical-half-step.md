# Check response conditioning at half the radius

The 0.0001° secant was ill-conditioned on c8 and c9. Test whether this is
a coarse finite-difference effect by repeating the nominal-power block at
0.00005° on the same starts. Use c2 as the better-conditioned control.
Run five fresh probes per topology, including the center. Charge 15 stock
objective calls and 15 auxiliary optical simulations. Require nominal centers
to reproduce stock loss and complex transfer exactly. Compare singular-value
ratios across the two radii. Ratios above 20 at both scales support local
near-collinearity at these measured scales. This is a fixed-state diagnostic.
