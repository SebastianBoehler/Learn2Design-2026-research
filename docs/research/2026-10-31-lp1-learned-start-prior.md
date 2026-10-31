# LP1: a start prior learned on other targets (October 31, 2026)

**Question.** Can a model trained on other targets tell which starts will end deep on an unseen target? And does the
start's own structure carry that signal, beyond the generic quality of the donor it came from? This is the offline
test of a learned global initialisation (human, Oct 31: "Yes, run it offline"). No cluster or API was used.

**Protocol.** Predeclared in the docstring of `fused2/lp1_readout.py` and in the fable-log. It was committed in
a76d38b5 (17:42) before any model was fitted.
- *Data:* INIT1 stage A. On each of 20 targets, 1,120–1,184 library donors (lib-v4 minus the target's own orbit; 23,435
  starts in all) were transplanted onto the target and run for 300 Adam steps, and the best 64 continued to 1500.
- *Reconstruction:* `fused2/lp1_features.py` rebuilds every transplanted start exactly as `init_sweep.py` did.
  Recomputed raw merits match the sweep to within 1e-3 on most donors. The remaining gaps of up to 0.15 on poor
  designs come from the local differometor-fast build, whose source hash differs from Galvani's. The features depend
  only on the start vector.
- *Features (137):* 128 topology-invariant structure counts and the donor's metadata.
  - single counts by group, property and class value (for example boundary mirrors at wall, cell masses at 200 kg);
  - joint counts: each space together with the classes of the two mirrors it connects;
  - per-port tuples of laser, squeezer, port mirror, space and mass;
  - donor metadata: S2fT's prior, donor loss, Hamming distance and fill fractions.
- *Model:* gradient-boosted trees with fixed settings, trained on the other 19 targets (leave one target out).
- *Selectors:* each selector picks 16 starts on the held-out target. "audit20" ranks by merit after the first 20 Adam
  steps. "hybrid" takes the model's top 128 and picks the 16 best of those after 20 steps.
- *Data and output:* `fused2/data/lp1-20261031/` (`features.npz`, `readout-20261031.txt`, `SHA256SUMS`, `env.txt`).

## Result

The regret is the best merit at 300 steps among the 16 chosen starts, minus the oracle's best. Lower is better; the
CIs are bootstrap 95 % over the 20 targets.

| selector | cost on the target | regret (CI) | Spearman with merit@300 |
|---|---|---|---|
| random 16 | none | +0.48 (+0.43 to +0.52) | — |
| donor quality (mean rank on the other targets) | none | +0.45 (+0.32 to +0.59) | +0.10 |
| learned, structure features only | none | +0.33 (+0.23 to +0.42) | +0.29 |
| learned, all features | none | +0.23 (+0.16 to +0.31) | +0.30 |
| S2fT's own selection | about 203 short auditions | +0.15 (+0.09 to +0.22) | — |
| audit20 | 20 steps on all starts | +0.11 (+0.06 to +0.17) | +0.39 |
| hybrid: learned top 128, then 20 steps | 20 steps on 128 starts | +0.10 (+0.05 to +0.16) | — |

Paired differences (negative means the first is better):
- *learned − random:* −0.24 (−0.30 to −0.19), better on 20/20.
- *learned − donor quality:* −0.22 (−0.35 to −0.09), better on 13/20.
- *structure only − donor quality:* −0.12 (−0.27 to +0.02), better on 12/20.
- *learned − S2fT:* +0.08 (+0.03 to +0.14), better on 5/20.
- *hybrid − audit20:* −0.01 (−0.06 to +0.04), median 0.

**Best merit at 1500 steps among the chosen 16 (mean).** Oracle −0.40, audit20 −0.31, hybrid −0.28, S2fT −0.24,
learned −0.16.

## What it means

1. **There is a learnable start prior, and it lives in the start's structure on the target, not in the donor's
   pedigree.** Without running anything on the new target, the model ranks starts with Spearman +0.30. The
   structure-only model reaches +0.29, while donor quality averaged over other targets reaches only +0.10, consistent
   with INIT1's finding that S2fT's prior and donor loss carry no information. Which mirrors, spaces and ports end up
   in which class after the transplant predicts how deep a start goes, and that rule carries over to unseen
   topologies.
2. **On its own the prior is weaker than a short trial.** Twenty Adam steps rank better (+0.39) than the model, and
   S2fT's audition beats the model alone. The dynamics of the first steps contain information that static structure
   does not.
3. **Its practical value is as a shortlist.** Model top 128 followed by 20 steps matches 20 steps on every start,
   at about a ninth of the trial cost. Both select clearly better than S2fT does today (regret 0.10–0.11 against
   0.15). Exploratory: this comparison was not paired in the protocol.
4. **It does not raise the ceiling.** All of these selectors choose among existing library donors, and even the
   oracle's best at 1500 steps averages −0.40 (its best four-hour runs reached −0.73 in INIT1). A learned prior makes
   finding the best basin faster and cheaper. Reaching −0.9 still needs starts that are not in the library, which
   means using this kind of model to generate structure rather than only to rank it.

**Caveats.**
- Merit after 20 steps comes from the 300-step schedule, not from a separate 20-step audition.
- The model was not tuned. A sequence or graph model might do better than pooled counts.
- Only 20 targets.

**Next decisive check (offline).** Does the structure model, trained on library starts, also rank the NC1 rule-built
starts by depth? Their merits after 300 steps are stored, and the starts can be regenerated from their seeds. If it
does, the model can steer a generator, through rejection sampling or a cross-entropy loop over skeleton classes,
towards structure outside the library. If it does not, the prior only works among starts that are already library-like.
