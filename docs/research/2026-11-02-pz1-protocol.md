# PZ1 protocol: the lock as start value, as parametrisation, and as the library's share (pre-registered November 2, 2026)

**Correction (2026-12-11).** Copied tunings can supply a good phase prior, while the target topology still determines the coupled operating point. The bound protection rationale concerns the tested sigmoid-Adam chart. [Claim ledger E3 and G4](../publications/preprint-202612/claim-ledger.md)

**Status.** Written and committed before any PZ1 run on a cluster. Nothing is submitted. Launch needs the user's go
for this campaign on Leonardo, account `aifac_p02_1675` only. This is exploration toward the paper topic.

**Why.** In [PF1](2026-11-02-pf1-result.md), setting every tuning of NC1's power starts to resonance closed 0.68 of
their gap to library transplants at 1500 steps, and routing then appeared on its own. Our explanation is that Adam,
in the sigmoid parametrisation, cannot find a resonance hundredths of a degree wide. Three questions follow, and each
arm answers one of them against an arm we have already measured on the same starts.

## Arms (`fused2/pz_sweep.py`, SHA-256 1cb703fb…)

| arm | start and parametrisation | paired with | question |
|---|---|---|---|
| chart | NC1 power starts unchanged; mirror tunings optimised in S2fTC's log chart (detuning 1e-10·sinh(w) around the nearest multiple of 180°, `chart.py` index `mirrors`), every other coordinate in the usual sigmoid | NC1 power | Can a parametrisation alone find the lock from generic starts? |
| resmid | PF1 resonly's starts with every mirror tuning moved by ∓360° to the middle of its box, the same physical value, where sigmoid steps are largest; beamsplitter tunings unchanged | PF1 resonly | Does the lock survive without the bound's protection? |
| librand | the library sweep's own transplant starts (lib-v4, INIT1 stage A) with every tuning redrawn uniformly in its box | library | How much of the library's depth is its lock? |

- **Why the chart might work:** a log chart turns each Adam step into a constant-factor change in detuning. A start
  45° off resonance can then reach a hundredth of a degree in about 40 steps, if the gradient points to resonance.
  S2fTC tested this chart only on library chains, which arrive already locked, and found no four-hour gain
  (−0.016 ± 0.025, 14 pairs, October 17).
- **Pairing, checked on R3 c2 at n = 1184:**
  - chart's mapped starts reproduce NC1 power's step-0 merits exactly;
  - resmid's starts reproduce PF1 resonly's;
  - librand uses the same 1162 transplants as the library sweep.
  The start generator depends on n, so pairing holds only at the default n.
- **Budget:** NC1 and PF1's budget (1184 starts, or the library's 1162 for librand; 300 steps, the best 64 to 1500),
  same merit, same 20 targets (`leonardo/pf1_cases.txt`).
- **Launcher:** `leonardo/pz1.sbatch` (4a5bd2d8…), five nodes of four targets, 5 h limit, about 50 A100-hours. A
  compile smoke of every target runs first on the debug QOS (`PZ1_SMOKE=1`). A target that fails is reported missing,
  not replaced.

## Readout (`fused2/pz1_readout.py`, d67dabe4…, committed with this protocol)

- **Primary:** per target, best and 8th-best merit at 1500 steps for
  - chart − NC1 power (parametrisation),
  - resmid − PF1 resonly (protection),
  - librand − library (the library's lock);
  each as a mean with bootstrap 95 % CI over targets, and the number of targets where the first arm is deeper.
- **Shares:** for each arm, the share of NC1 power's gap to the library it closes, as in PF1. For librand,
  1 − share is the part of the library's advantage that its lock carries.
- **Secondary:** the same at 300 steps; chart − resonly, chart − library and resmid − library; starts below 0; the
  finals census (hot legs, series pairs, resonant tunings).
- **Controls:** NC1 and the library ran on Galvani, and PF1 on Leonardo. Q5 found no cluster offset beyond a few
  hundredths.

## How we will read it

We report effect sizes with intervals and no pass/fail cut.

- **chart close to resonly:** the lock is a parametrisation problem. A periodic log chart for tunings is a generic fix
  that needs no domain knowledge of where resonance sits. That is a stronger and more transferable claim than a
  resonant start.
- **chart close to NC1 power:** the parametrisation alone does not find the lock, because the gradient far from
  resonance does not point to it. Writing the value in, which needs physics, is then necessary.
- **resmid close to resonly:** the value matters and the bound's protection does not.
- **resmid much worse:** Adam's early large steps destroy an unprotected lock, so protection is part of the
  mechanism.
- **librand close to NC1 power:** the library's advantage is almost all lock.
- **librand close to the library:** the lock is redundant inside the library, and its value lies elsewhere.
- **Read together:** the library advantage splits into its lock and the rest, measured from both sides (PF1 adds
  the lock to generic starts; librand removes it from library starts).

**Limits.** 1500 Adam steps, not four hours; one chart (S2fTC's scale 1e-10, mirrors only); uniform redraws for
librand also detune the beamsplitter tunings, which PF1 set at ±360°, as in resonly.

*Change before any screen run, November 3:* the five screen jobs waited about 20 hours without starting
(Slurm reason `PartitionConfig`, shared by about 6,900 jobs across the cluster). At the author's request their time
limit was lowered from 5:00 to 3:15 with `scontrol update`, so they fit shorter gaps in the schedule. PF1 ran the same
three-arm budget in 2:02–2:31 per node. The code, cases and readout are unchanged; a target cut off by the limit is
reported missing.
