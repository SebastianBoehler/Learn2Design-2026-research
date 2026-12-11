# Check A: does the topology's longest series chain limit depth? (November 26, 2026)

**Correction (2026-12-11).** The leaders' official ten-case means range from −0.935 to −0.904. The census rules out requiring three directly linked directional-beamsplitter legs for leader-level scores on these cases. It does not bound other routes or establish a family ceiling. [Claim ledger A2 and G8](../publications/preprint-202612/claim-ledger.md)

**Question.** The Round 4 leaders reach about −0.93 mean loss on every UIFO target; our deepest designs stall near
−0.82 with arms at the 3.5 MW limit. The physics review read deep designs as one carrier routed through two or three
long arms in series, joined at directional-beamsplitter (dbs) cells, and estimated that a third series arm is worth
roughly the remaining gap. PF1 already showed that writing a random 2–3-leg chain into a resonant start adds nothing
at 1500 steps ([PF1 result](2026-11-02-pf1-result.md)). Not yet tested: whether the longest chain a topology admits
caps depth, so that our designs use fewer series arms than they could. This is an offline CPU census of stored
designs; no design was assigned a chain length, so everything below is association.

**Method and data.**
- *Code:* `.journal/day-review-20261011/fused2/chainmax_census.py` and `chainmax_readout.py`. Raw rows, one per
  topology and one per design with all leg powers, are in `.journal/day-review-20261011/fused2/data/chainmax-20261126/`
  (`census-[0-9].jsonl` long-horizon pass, `census-f[0-9].jsonl` finals pass, `readout.txt`).
- *Definitions:* legs, hot legs and the chain rule are PF0/PF1's. A leg is hot when both its end mirrors carry more
  than 3 MW (or 1 MW) of carrier power; a chain joins consecutive legs at distinct dbs cells. The topology maximum
  (lmax) extends `pf_sweep.chains()` from 3 legs to a cap of 8 and counts the distinct longest chains. The realised
  length is the longest chain among a design's hot legs, under the same rule.
- *Designs:* 206 long-horizon designs on 20 topologies (the 20 INIT1 four-hour endpoints, 30 H2H four-hour runs, the
  10 Round 4 fast-core bests and the 146 stored R3 designs behind deep20), and 720 finals from PF1, PZ1 and KL1 at
  1500 steps (the best 4 of each arm's best 16, 3 arms, 20 targets). The finals were capped at 4 per arm for CPU time.
- *Uncertainty:* 95 % percentile intervals from 4000 bootstrap draws over topologies.

## What we found

1. **Topologies admit far longer chains than any design uses.** The longest admissible dbs chain ranges from 2 legs
   (3 topologies) to 8 (2 topologies), with a median of 4.5, and each topology has 9–54 distinct longest chains. The
   long-horizon designs realise a mean hot chain of 1.85 legs above 3 MW, and only 10 of 206 reach 3. The deepest design
   on each topology realises 2 legs on 18 of 20 topologies and sits at the topology maximum on only the 3 topologies
   whose maximum is 2. Counting junctions at any cell instead of only dbs cells barely changes this (mean 1.90 legs,
   19 of 206 with three); the deepest designs' chains are the same two legs.

2. **Within a topology, depth does not track chain length among long-horizon designs.** The within-topology slope of
   loss on realised 3 MW chain length is +0.03 per leg (CI −0.05 to +0.09). Designs with three hot legs in series sit
   0.05 above their topology's mean loss (CI −0.04 to +0.15), those with two at −0.00, those with one at +0.00. On
   R3 c2 the INIT1 endpoint that runs the three-leg chain named in the physics review reaches −0.73; the deepest stored
   design on the same topology reaches −0.82 with two of those legs.

3. **At 1500 steps, being routed matters, not the third leg.** Among the PF1/PZ1/KL1 finals the association is
   strong but carried by unrouted designs. Finals with no hot leg sit 0.80 above their topology mean (CI 0.70 to 0.91),
   with one leg 0.23 below, with two 0.35 below (CI −0.38 to −0.32) and with three 0.39 below (CI −0.50 to −0.29; 10
   designs). The step from two to three legs is a few hundredths and within noise; the step from none to two is more
   than a full loss unit. This matches PF1: routing follows the resonant lock.

4. **Between topologies, more dbs cells go with slightly deeper bests, and the leaders show no ceiling.** The deepest
   long-horizon design per topology is 0.027 deeper per unit of lmax (CI 0.013 to 0.041), about 0.16 across the
   observed range. The dbs count gives the same slope (0.031 per cell) and correlates 0.87 with lmax, and the best
   designs on high-lmax topologies still use two legs, so this is a topology-richness association, not a chain
   effect. The Round 4 leader's final loss does not vary with lmax (+0.004 per leg, CI −0.008 to +0.014 over the 10
   R4 topologies). It reaches −0.96 and −0.94 on the two R4 topologies whose longest dbs chain is 2 legs.

## What it means

- **The chain-count hypothesis is out as the explanation of the gap.** Our deep designs do use fewer series arms than
  their topologies allow, but depth does not rise with realised length within a topology, and the leaders reach
  −0.94 to −0.96 where no chain longer than two dbs-joined legs exists. A third arm is neither necessary for leader
  depth nor associated with ours.
- **A GPU test of building or holding maximum-length chains is not supported by this census.** The decisive
  observation is the leaders on the two-leg topologies; it does not depend on the correlational slopes.
- **Where the gap is not:** routing into two megawatt arms is reached by every deep design and by most resonant
  finals. What separates −0.82 from −0.95 must lie elsewhere, for example in the readout network or in the
  non-carrier response, which this census does not measure.

**Limits.**
- The hot-leg test uses carrier power at the mirrors; it does not check that the dbs actually routes the carrier
  from one chain leg into the next, so admissible and realised chains are both upper bounds on true series routing.
- The cap of 8 binds on two topologies; their true maximum may be longer, which only strengthens finding 1.
- We do not have the leaders' designs, so we cannot say how many hot arms they run, only that their topologies do
  not admit more than two dbs-joined legs on R4 c8 and c9.
- Long-horizon designs mix sources and horizons (four-hour endpoints and stored R3 designs); within-topology
  contrasts absorb topology but not source. The 1500-step finals use 4 of 16 stored designs per arm.
