# GM1 follow-up: model samples against BASE's fresh starts (plan and decision rule, December 1, 2026)

**Question.** A learned start generator would enter BASE through the 256 fresh random resonant starts, not by replacing
library transplants. GM1 (`2026-11-29-gm1-result.md`) compared its model samples only with lib-v5 transplants and was
shallower on all ten held-out targets: +0.13 (+0.07 to +0.19) at 1,500 steps. Do the same samples beat the fresh
starts they would replace?

**Setup.** This reuses GM1's protocol and code unchanged (`lab/gm1/gm_sweep.py`; remote copy sha 96f363bd). Every
start gets 300 Adam steps of S2fT's audition update, and the best 64 per arm continue to 1,500 steps. Each arm has 256
starts, the size of BASE's fresh slot:

- `fresh`: BASE's `fresh_starts` rule, seeded as `hx5_runner` seeds it for optimizer seed 1. A test checks it against
  `global_phase.fresh_starts`.
- `gm`: a random 256 of GM1's existing model samples, from loss condition −0.8.
- `lib`: a random 256 lib-v5 transplants, as context.

There are four held-out fresh-3 targets, f3-c2 to f3-c5. Their C4 orbits are in neither lib-v5 nor GM1's training
data. All arms of a target run on one GPU, and the run uses one Leonardo node charged to aifac_p02_1675. Starts are in
`fused2/data/gm1-20261129/fresh-check/` and the driver is `lab/gm1/fresh_check.py`.

**Decision rule (stated before launch).** The primary statistic is gm − fresh in each arm's best merit at 1,500 steps,
paired over the four targets, reported as the mean with a bootstrap 95 % CI. The mixed-start method (gm samples in the
fresh slot) is built and screened at 1,200 s only if that CI lies below 0. The 300-step best, the 8th best at 1,500
steps and the number of continued starts below 0 are reported but do not decide. With four targets the CI is wide, so
a level result stops the line rather than calling for more draws.
