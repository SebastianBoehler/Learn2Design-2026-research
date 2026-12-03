# Blind cap-aware local fit pilot

Frozen research rule after the 02:15 diagnostics. The two positive controls
establish recoverability of a known response near a feasible operating point.
The earlier random-direction blind screen used a different intervention and
failed its advancement rule. This protocol tests whether a measured local
response Jacobian provides useful stock-loss improvements at equal cost.

## Cases, blindness and feasibility

Use only the frozen c2, c8 recovery and c9 template starts, including their
already validated laser powers and exact requested nominal chart. They are
outcome-exposed development topologies. Freeze input and worker hashes before
execution. The worker may see only topology, template roles, start vector and
new stock measurements. Keep retained designs, losses and transfer targets in
the final readout. Use float64 CPU native stock evaluation across the exact
stock frequency grid. Freeze all coordinates except the two end-mirror tunings.
Hold laser power fixed within each arm and test 1.00 and 0.99 start power in
separate matched blocks. Count both blocks as one topology, with nominal power
primary. Enforce native parameter bounds and re-evaluate all three stock cap
groups at every scored point. Reject infeasible proposals without projection,
and charge their calls. Report any infeasible start as an incomplete block.

## Matched interventions

Use the same orthonormal common and differential basis in all three arms. Use
four predeclared radii of 0.0000001°, 0.000001°, 0.00001° and 0.0001° in the
shared setup. Stock-score the center and both signs of each direction at every
radius (17 shared calls per case and power block). Choose the largest radius
with all four neighbors feasible and relative complex-transfer displacement at
most 0.25 for each. If no radius qualifies, record a setup failure for all arms.
The center is the initial point in every arm. Share setup only for radius and
initial response, and do not admit setup neighbors as winners.

The target is a 0.02 reduction in base-10 log quantum-noise-to-transfer at each
stock frequency, from that block's initial measured spectrum. Minimize the
squared positive residual above the target. Weight all frequencies equally.
Compare three search arms:

1. Joint response fitting uses a two-coordinate damped Gauss–Newton step.
   Compute the ratio Jacobian by centered differences at one quarter radius.
   Use damping of 0.01 times the largest squared singular value. Bound the Euclidean
   norm of the proposal to the calibrated radius. Compare full and half steps.
2. Sequential response fitting uses the same differences and damping with only
   one coordinate active. Alternate common and differential on successive cycles.
3. Direct stock-loss search tests matched axial and combined moves and accepts
   changes by stock loss. Test both signs of each axis, plus paired opposite
   diagonal steps, alternating the diagonal orientation each cycle. All moves
   have the same maximum Euclidean radius.

Use six new probes per cycle for eight cycles in every arm. In the two fitting
arms the four finite differences and two step trials all count, and any scored
point may update the arm's best feasible stock discovery. For the fitting arms, move the center to the best feasible full or half step
only when that step lowers the response residual. For direct search, move to
the best feasible proposal only when it lowers stock loss. Keep the center
when no eligible move improves the arm's criterion.
Use out-of-bounds slots to evaluate the unchanged center and charge the
measurement. A zero Jacobian similarly uses center evaluations for both step
trials. Finish from each arm's best feasible stock discovery using four rounds
of the same four signed axis probes, at radius times 1, 0.5, 0.25 and 0.125.
Accept by stock loss. Each arm uses 64 stock probes per block, plus the 17 shared
setup calls. A complete six-block pilot uses 1,254 stock calls and at most
18 additional independent calls for one rescore per arm winner per block.

## Interpretation

Require the joint arm to beat both controls by at least 0.03 stock loss on the
same verified feasible point on at least two of three nominal-power cases.
A reduced-power result describes power sensitivity and cannot rescue the
nominal gate. Report target residual, candidate loss, cap margins, actual call
counts and rejection rates. Independently validate the winner vectors with the
stock evaluator before scoring the gate. Retained finals are readout-only
context. Advance only to separately frozen unseen topologies and budget-matched
ordinary continuation. This protocol is prepared locally and has no execution
or promotion result.
