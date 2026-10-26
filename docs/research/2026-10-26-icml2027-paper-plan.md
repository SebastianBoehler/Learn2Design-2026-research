# ICML 2027 paper plan: when do libraries of solved designs pay off? (October 26, 2026)

Decision (user, Oct 26): target ICML 2027 with an independent paper. A NeurIPS 2027 Datasets & Benchmarks paper
(designs + fast simulator + held-out benchmark) is the follow-up. Compute: EuroHPC award 1675 (Leonardo BOOSTER,
5,000 A100 GPU-h, Oct 26 2026 – Jan 26 2027; handoff in `sunderlabs/docs/2026-10-26-learn2design-eurohpc-handoff.md`).
Status: plan only. Nothing is launched, and no GPU budget is approved.

## Constraints to resolve first

- **Deadline:** not published yet. A third-party tracker estimates abstracts on Jan 16 and papers on Jan 22, 2027
  AoE, from the previous cycle ([OpenCurious](https://www.opencurious.com/ai-conference-deadlines/icml-2027)). Plan
  for that date and recheck icml.cc monthly.
- **Challenge publication rules** (official README, read Oct 26):
  - Reports are confidential to the organizers at first and are not made public without author approval.
  - Participants keep copyright in their reports and methods.
  - Eligible teams are invited to co-author a joint competition-review paper.
  - The rules set no embargo period or individual-publication date, and say nothing about releasing data or designs.
  - The organizers' email adds SPRIND confidentiality for the report.
  - **Action:** before submitting, ask the organizers in writing whether an independent paper may describe our method
    and use the challenge topologies and our designs, and when. This is the user's message to send.
- **Anonymity:** ICML is double-blind. Do not post the preprint or the dataset before the organizers agree.
- **Accounting:** charge only 1675's own Slurm account. It was not provisioned on Oct 26; recheck `saldo -b`.

## The claim (a hypothesis, to be tested)

Libraries of solved designs reduce the **total** compute to solve new tasks, counting what it cost to build the
library, when three conditions hold:
- **(i) Cold starts rarely reach the good region:** a rugged landscape with low cold lock rates.
- **(ii) Value lies in a precise joint setting of continuous parameters**, which descent can keep but cannot easily
  find.
- **(iii) The representation has the same meaning across tasks:** a shared component vocabulary and matched fidelity.

The deliverable is a break-even curve: the number of target tasks after which library + search beats strong cold
search at equal total compute, together with a predictor of which side a new family falls on.

## Evidence we already have, organised by the claim

| Evidence | Condition it speaks to | Note |
|---|---|---|
| Challenge: 629 vs 449 on 20 fresh topologies, Δ −0.64 [−0.77, −0.51] | (i)–(iii) hold, transfer helps | `fresh-629-449` runs; report Sec. 1 |
| Zero-shot: no no-donor arm closes the gap (`2026-10-25-zero-shot-result.md`) | (i): cold search fails | 139/140 runs |
| Resonance stage 0 and routing follow-up (`2026-10-25-resonance-stage0-result.md`) | (ii): oracle discrete states recover only about half | mechanism |
| F2 market (`2026-10-21-f2-market-result.md`) | positive, synthetic | lock 31 % vs cold 2 % |
| O4 esQueranto (`lab/transfer/o4_esqueranto/campaign/final-20261023.json`) | positive; shuffled donors recover ~60 % | separates structure from scale |
| O3 PyTheus (`2026-10-20-o3-pytheus-result.md`) | (i) fails: cold already succeeds, no gain | negative control |
| O2 photonics (`2026-10-21-o2-photonics-result.md`, grid20) | (iii) fails: the coarse-grid gain does not survive fine resimulation | fidelity |
| Depth transfer (`2026-10-23-depth-transfer-result.md`) | late stages do not transfer | narrows the claim |
| O6 QAOA (`2026-10-25-o6-qaoa-protocol.md`) | running on Galvani | has a parameter-transfer literature baseline |
| Fast simulator (`2026-10-17-fast-simulator-findings.md`), Finesse cross-check | enables the compute accounting | 20–26× reference |

## Gaps a reviewer would hit, and the experiments that close them

1. **Library cost is not yet counted anywhere.**
   - **Experiment:** break-even curves on the challenge family. Vary library size (0, 50, 200, 800) and the number of
     target tasks.
   - **Budget:** library construction plus target search at equal total GPU-hours.
   - This is the paper's central figure.
   - **Cost:** about 1,000–1,500 GPU-h on Leonardo, after qualification.
2. **Too few families with strong external baselines.** Add two, each gated by a cheap cold-start pilot (the O3
   lesson: if cold already succeeds, expect no gain).
   - **Multilayer thin-film filters** (the proposal's second family): fast, differentiable transfer-matrix physics,
     with established optimizers (needle method and evolutionary baselines) to beat.
     - **Pilot:** cold lock rate on 5 targets, run on the Mac.
   - **Photonic inverse design at matched fidelity:** redo O2 optimising on the fine grid, against a published
     photonics benchmark.
     - **Pilot:** cost per fine-grid evaluation.
3. **Predicting the side in advance.** Measure (i)–(iii) on every family before its transfer run. Cold lock rate,
   ruggedness (basin count) and vocabulary overlap give a pre-registered prediction to test against each result.
4. **Strong baselines everywhere:** tuned cold search with restarts, CMA-ES/evolutionary where standard, shuffled
   donors, and nearest-neighbour warm starts. Use equal compute and paired seeds.
5. **Replication:** an independent rerun of the main challenge result on Leonardo A100s with a recorded source
   identity. Don't compare its timings with H100.

## Optional application section

Quantum phase estimation with esQueranto states under realistic loss.
- **First check:** score the existing O4 states by quantum Fisher information under loss before any GPU use.
- **Use:** if the states show an advantage, it becomes the application paragraph; otherwise it stays out.

## Timeline (backwards from the estimated Jan 22 deadline)

- **Oct 26 – Nov 4:** finish and send the challenge report (priority).
  - Thin-film and fine-grid photonics pilots on the Mac/Galvani.
  - Leonardo qualification once 1675 is active (≤ 200 GPU-h).
- **Nov 5 – Dec 15:** break-even campaign (gap 1) and the two new families (gap 2), with predictions registered
  before each run.
- **Dec 15 – Jan 10:** baselines and replication (gaps 4–5), figures, the mechanism section.
- **Jan 10 – 22:** writing, internal persona reviews, anonymisation, supplementary code.

## Next actions

1. Draft the organizer question on independent publication (the user sends it).
2. Thin-film cold-start pilot (local, small).
3. Recheck 1675 provisioning. Once it's active: qualification smoke job, then pick the first campaign and its
   GPU-h with the user.
