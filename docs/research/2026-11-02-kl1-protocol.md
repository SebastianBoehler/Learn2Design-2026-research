# KL1 protocol: a knowledge library instead of a design library (pre-registered November 2, 2026)

**Status.** Written and committed before any KL1 run on a cluster. The user asked to push the idea of reading solved
designs and writing new starts from them, and to queue runs ("keep pushing on this idea little more do and queue
some runs"). Leonardo, `aifac_p02_1675` only. Exploration toward the paper topic.

**Idea.** A library helps by transplanting whole solved designs. PF0 and PF1 did by hand what an agent could do: read
the solved designs, extract what they share, and write that into fresh starts. Writing the lock alone closed 0.68 of
NC1 power's gap to the library. KL1 automates the reading. A reader maps every parameter to a physical role using the
topology string alone, and the donor designs become a table of values per role: a knowledge library. Starts are
written from that table, so no donor's design is transplanted.

## The reader (`fused2/kl_sweep.py`, `role`)

| parameter | role |
|---|---|
| port component (laser power, squeezer dB and angle, detector or homodyne angle) | property and port type (L, S, D, H) |
| port mirror and its suspension | property and the port type behind it |
| space to a port | length and port type |
| cell mirror ml / mr / mt / mb | property, cell letter, side, and what the side faces (a cell or a port type) |
| beamsplitter centre | property and cell letter |
| space between cells | length and the two cell letters |

- **Coverage on R3 c2:** the reader recognises all 193 keys and every library key it was tried on. The 1162 donors
  outside R3 c2's own orbit fill 549 roles, and every target key finds its role.
- **The pool:** per target, the same donors S2fT may transplant, which excludes the target's own C4 orbit, so the
  knowledge is read from other topologies.

## Arms (the ladder) and budget

| rung | starts | source |
|---|---|---|
| 0 | NC1 power | NC1, measured |
| lock | NC1 power with resonant tunings | PF1 resonly, measured |
| **marg** | resonant tunings; every other value from the donors' pooled values for its property | KL1 |
| **role** | resonant tunings; every other value from the donors' values for its role | KL1 |
| **roletun** | every value from its role, tunings included (the library's own detunings) | KL1 |
| 1 | library transplants (INIT1 stage A) | measured |

- **Independent draws:** each coordinate is drawn on its own, so no donor's joint operating point survives.
  library − roletun is what the solved joint values add on top of the role table.
- **Budget:** as NC1 and PF1: 1184 starts, 300 steps, the best 64 to 1500, 20 targets (`leonardo/pf1_cases.txt`).
- **Launcher:** `leonardo/kl1.sbatch`, five nodes of four targets, about 50 A100-hours, compile smoke of every target
  first. A failing target is reported missing.

## Readout (`fused2/kl1_readout.py`, committed with this protocol)

- **Primary:** best and 8th-best merit at 1500 steps for each rung minus the rung below (marg − resonly, role − marg,
  roletun − role, library − roletun) and each KL1 arm minus the library; bootstrap 95 % CI over targets, and the
  number of targets where the first is deeper.
- **Share:** the share of NC1 power's gap to the library each rung closes.
- **Secondary:** the same at 300 steps; starts below 0; the finals census.

## How we will read it

Effect sizes with intervals, no pass/fail cut.

- **role close to the library:** a table of values per role, read from other topologies, replaces transplanting
  designs. The library then works as a knowledge source, and an agent that reads designs and writes starts is a
  general recipe; the cross-family claim would follow from repeating it in another family.
- **marg ≈ role:** the role adds nothing beyond the value range of each property. That is B4's "value scale, not
  structure" result, now in UIFO.
- **roletun clearly deeper than role:** the library's specific detunings, its readout, carry information that
  resonance alone lacks.
- **library clearly deeper than roletun:** the joint operating point of a solved design matters, and no per-role
  table recovers it. That would be the population effect from PF1 in another form.

**Limits.** One reader, written by us; independent draws; 1500 steps; the same 20 targets as NC1, PF1 and PZ1.

## Local check (CPU, R3 c2, 32 starts, 300/600 steps)

We ran `kl_sweep.py` on the Mac CPU with the differometor-fast objective, using 32 starts per arm: the best 8 after
300 steps were continued to 600 (`fused2/data/kl1-local-20261102/`).

| arm | feasible at step 0 | best at 300 | 8th best at 300 | best at 600 |
|---|---|---|---|---|
| marg | 26/32 | 0.47 | 2.16 | 0.45 |
| role | 23/32 | 0.59 | 1.41 | 0.28 |
| roletun | 29/32 | 0.66 | 1.84 | 0.62 |

- **Feasibility:** unlike resonance-only starts (1 of 32 feasible at step 0), knowledge-library starts are mostly
  feasible from the start.
- **What the numbers show:** that the arms run and are not dead by construction. One target and 32 starts give no
  estimate of the screen's result.
- **Tests:** `lab/tests/test_kl_sweep.py`, 3 passed.
- **Hashes:** kl_sweep.py f7740947…, kl1_readout.py 20050a1a…, kl1.sbatch
  3fb9d06b….

*Change before any screen run, November 3:* the five screen jobs waited about 20 hours without starting
(Slurm reason `PartitionConfig`, shared by about 6,900 jobs across the cluster). At the author's request their time
limit was lowered from 5:00 to 3:15 with `scontrol update`, so they fit shorter gaps in the schedule. PF1 ran the same
three-arm budget in 2:02–2:31 per node. The code, cases and readout are unchanged; a target cut off by the limit is
reported missing.
