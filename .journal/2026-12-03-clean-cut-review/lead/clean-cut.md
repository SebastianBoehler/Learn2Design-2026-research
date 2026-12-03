# Clean cut — December 3, 2026 (lead synthesis)

Inputs: [Opus audit](../opus/final.md), [GPT literature and audit](../gpt/final.md), [board](../board.md),
and one lead check ([mass census](mass-census.jsonl), `mass_census.py`). Local reads, local CPU and public web
only; no cluster action. Both reviewers ran 12:05–13:06 Berlin and reviewed each other's posts.

## What changed

1. **The 1,200-s gate judged a compressed run, not an early view of a 4-h run.** BASE scales its schedule to the
   budget (`steered-r14.py:63` switch at half the remaining time; `:90` LR annealed over the remaining time). In
   a 20-min screen it finishes annealed at about −0.62; at native 4 h its first full-grid value appears near
   2,920 s. A policy that needs absolute time gets "none" or "fail" (`lab/agentkit/gate.py:61–69`). GS1 global40,
   our one confirmed 4-h gain (−0.133 [−0.220, −0.052], 8/10), has no value before 2,931 s. None of 34 recorded
   1,200-s scores was deeper beyond noise, and no known 4-h positive calibrates the screen. The native 4-h
   campaigns (CT1, GS1, GX1, H2H, ST1, b10x, split) are unaffected. Lab rounds R1–R12 and HX6 read as "level
   under a 12×-compressed schedule".
2. **Our depth is optomechanical signal gain from a small block of light mirrors.** Lead check on all ten ST1
   polished Round 4 endpoints (stock objective, x64): moving only the 3–8 masses below 0.1 kg to the 200-kg bound
   raises loss by +1.45 to +3.20 (mean +2.46, 10/10 still feasible, power caps unchanged); moving all other
   masses costs +0.09 on average (max +0.39). The loss comes from signal transfer, not noise. The block is
   joint: the largest single mirror explains 0.24–3.21 of it. The reviewers found the same on c2, c9, c10.
3. **"Injected squeezing does nothing in this simulator" is wrong as stated.** The stock objective propagates
   squeezing (Voyager reference: quantum ASD ×0.32–0.40 at 10 dB; a coupled route on c9 gains 0.098). True and
   narrower: our deep designs are quantum-limited and decoupled from every squeezer (loss change ≤ 2e-5).
   Squeezing is not shown to be the leaders' mechanism either: on 29 public topologies without a squeeze route in
   the enumerated graph, the leaders still average −0.94.
4. **The leader story was over-read.** No leader parameter vectors exist in any release. asuka's low call count
   identifies no optimiser. seament logs about 136k evaluations, like us, and its checkpoints fall from −0.04 at
   15 min to −0.92 at 2 h (upper bounds). "A few thousand private gradient steps", "a structural prior, not the
   optimiser" and "a more power-efficient family" are not supported.
5. **DX1's negatives are narrower than written.** The laser "exact projection" uses the previous step's powers
   and ignores the detector group (`lab/dx1/opt.py:100–106`). The Voyager-style templates start every mass at
   200 kg (`template.py:152`), which switches off the mechanism in item 2, and uniform lightening from there is
   uphill. Read as: heavy-mass templates with this projection do not reach depth.
6. **Published wording that is wrong.** "Would place third at 15 and 30 min" (poster Fig. 4, talk, numbers.yaml
   :38): at 30 min penntagon (−0.585) is ahead of split (−0.472), and split's 190–275 s compile is not charged.
   The poster is already ordered.
7. **Smaller.** `lab score` takes its noise from unrecorded batches for recorded runs (conservative, no verdict
   flips; patch in `opus/score-record-noise.patch`, not applied). The Dec 3 replay "+0.239 headroom" is one
   topology, a cold +2.8 → +0.03 regime, at 8× the continuation work. The i055 slot pilot had diverged before
   the intervention.

## What held (recomputed from raw)

Official Round 4 means and rank; HX5 nulls; HX6 block 1 (21/30 at 300 s, 0/30 at 1,200 s); GS1 and ST1 tables;
split's 1-h lead (−0.046, 9/10) and level 4-h result; BASE rerun same route 11/12; stock rescoring of 4-h
endpoints; x64 L-BFGS-B and BFGS tested at 4 h and worse than Adam (ours and the organizers' baselines);
global finesse continuation tested at 4 h and worse.

## What next (today), with the literature

No experiment that fits today has a credible path to −0.9. Every generator we built lands in or behind our
family, and the leaders' mechanism is unobserved. The useful last step is the one the audit opened:

1. **Now, CPU only:** turn item 2 into a source preflight. On fresh topologies, find starts with a measurable
   light-mass signal response (in-bounds mass ablation, complex strain transfer by band, all caps, chart round
   trip reproducing the stock score). This follows the published deep solutions: Urania's supernova design uses
   a 17 m cavity with 10 g mirrors and about 1,000× optomechanical signal amplification (PRX 15, 021012, §IV),
   and optical-spring theory says such gain needs jointly set detunings (Buonanno and Chen, gr-qc/0107021).
2. **If three sources qualify (owner go-ahead needed, about 24 A100-h, native 4 h, compile charged):** paired
   continuation from the same source, a jointly tracked light-mass/detuning block against plain continuation,
   judged at 4 h, never at 1,200 s. It decides one paper sentence (does a constructed optomechanical source
   reach our family's depth?). Strongest objection: the constructed sources start two decades of transfer
   below our endpoints.
3. **Not recommended today:** the admission replay (allocation only, cold regime), SQP across a route, guided
   GM1 generation (no Torch–JAX bridge), route archives. Each is a week, not a day.

Then stop experiments and fix the paper, deck and number registry per the list in `opus/final.md` §5.
