# GEN1 protocol: whole-design starts without transplanting a design (pre-registered November 5, 2026)

**Status.** Written and committed before any GEN1 run on a cluster. Nothing is submitted. The user asked for the
whole-design generator as a follow-up ("do the follow up exp then like second family and whole design generator").
Launch on Leonardo, `aifac_p02_1675` only, needs the user's go for this campaign and a fresh certificate; the user is
travelling. This is exploration toward the paper topic.

**Why.** In [KL1](2026-11-05-kl1-result.md), drawing every value from the donors' values for its role, with the lock
written in, closed 0.74 of NC1 power's gap to the library. The library stayed 0.31 deeper on every target. KL1 drew
each coordinate independently, so it could not tell whether the missing quarter needs one donor's values together,
the exact position-based transplant, or just correlations that a generative model could learn.

## Arms (`fused2/gen_sweep.py`)

Every arm writes resonant tunings at the bound, as KL1 role does. The arms differ only in how the other values are
drawn.

| arm | non-tuning values | question |
|---|---|---|
| align | one donor per start, projected role by role onto the target; roles the donor lacks fall back to KL1's role pool | does a donor's joint operating point, mapped by role, carry the last quarter? |
| gauss | samples of a Gaussian with the projected donors' mean and full covariance, in the objective's z coordinates | does a simple joint model of whole designs reproduce it, without copying any donor? |
| gaussdiag | the same Gaussian with diagonal covariance | control for gauss: independent coordinates with Gaussian marginals |

- **Same pool as KL1:** the donors exclude the target's own symmetry orbit.
- **Two mappings:** the library transplant maps by grid position (identical keys, property median as fallback), while
  align maps by physical role. library − align therefore measures what the position mapping keeps beyond the role
  mapping.
- **Budget:** as NC1, PF1, PZ1 and KL1: 1184 starts, 300 steps, the best 64 to 1500, the same 20 targets
  (`leonardo/pf1_cases.txt`).
- **Launcher:** `leonardo/gen1.sbatch`, five nodes of four targets, 3:15 limit (KL1's 2:16–2:45 plus headroom), about
  50 A100-hours. A compile smoke of every target runs first (`GEN1_SMOKE=1`). A failing target is reported missing.
- **References,** measured on the same targets: NC1 power, PF1 resonly, KL1 role and the library sweep.

## Readout (`fused2/gen1_readout.py`, committed with this protocol)

- **Primary:** the best and 8th-best merit at 1500 steps for each pair below, as a mean with bootstrap 95 % CI over
  targets, and the number of targets where the first arm is deeper:
  - align − role, gauss − role, gaussdiag − role;
  - gauss − gaussdiag;
  - align − gauss;
  - library − align, library − gauss.
- **Share:** the share of NC1 power's gap to the library each arm closes.
- **Secondary:**
  - the same at 300 steps;
  - starts below 0;
  - the finals census;
  - the projected donors' role coverage.

## How we will read it

Effect sizes with intervals, no pass/fail cut.

- **align close to the library:** a donor's values together carry the last quarter, and the role mapping keeps them.
  A reader that projects whole designs by role then replaces position-based transplants, and it works across
  topologies.
- **align close to role:** the joint quarter does not survive the role mapping, so the position-based transplant
  keeps something the roles miss.
- **gauss clearly deeper than gaussdiag, and close to align:** second-order structure carries the joint quarter, so
  a generative model of whole designs is a real alternative to a library. The next rung would be a stronger model.
- **gauss ≈ gaussdiag:** the joint structure is not captured by a Gaussian, so a stronger generator or the donors
  themselves are needed.

**Limits.**
- The horizon is 1500 steps.
- There is one projection, and roles a donor lacks are filled independently.
- There is one Gaussian, fitted per target to about 1160 projected donors in about 190 dimensions.
- The same 20 targets were used as in NC1, PF1, PZ1 and KL1.

## Local check (CPU, R3 c2, 32 starts, 300/600 steps)

It ran on the Mac at low priority beside the QAOA ladder, with the same wall limit, and was stopped before its first
arm finished. It only confirmed that the projection runs: 1162 projected donors on R3 c2, mean role coverage 0.61
(`fused2/data/gen1-local-20261105/r3-c2.log`). The cluster compile smoke is the first end-to-end run. Tests: `lab/tests/test_gen_sweep.py`, 2 passed. They check that a projected row keeps one
donor's role values, that starts stay in bounds with resonant tunings, and that gauss has stronger correlations than
gaussdiag.

Hashes at pre-registration: gen_sweep.py 01ee4319…, gen1_readout.py e8cc4ea7…, gen1.sbatch b5915a3a….
