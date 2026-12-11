# HX1 follow-up result: four hours, twenty more rounds, a second replicate and fresh topologies (November 27, 2026)

**Correction (2026-12-11).** The reported 30-minute level with seament compares an A100 run with the organizer's H100 checkpoint upper bounds. It cannot establish a tie. The measured replicate reversal and matched fresh-set contrasts retain their own scopes. [Claim ledger A4 and D9](../publications/preprint-202612/claim-ledger.md)

**Status and setup.**
- *Protocol:* [follow-up protocol](2026-11-27-hx1-followup-protocol.md), committed as 9ab259c9 before any follow-up
  score, with dated deviations (A moved to Galvani with a matched control; S2fTX warmup hang on Galvani; two Galvani
  login outages). Readouts: `lab/hx1/followup.py` (`conf4h-readout`, `stage-readout`, `fresh-readout`, `arms`).
- *Runs:* Leonardo `aifac_p02_1675`: B rounds 21–40 (debug QOS, 65335950 onwards, all in `fused2/leonardo/submitted.txt`),
  fresh stage `fresh-leo-b0…b13` (65344159, 65344165, 65363377–65363398), Round 4 second look `r4-leo-b0…b9`
  (65363399–65367863). Galvani `gehler`/`a100-galvani` (one A100 each, controller `lab/hx1/galvani/submit.sh`):
  smoke 3171182, replicate-2 rounds 3171219 onwards (round 20 rerun as `r20b`), fresh stage `fresh-gal-b0/b3/b4/b5`,
  A `c4g-*` 3171870–3173832. IDs in `data/hx1-20261126/galvani-submitted.txt` and `data/hx1r2-20261127/galvani-submitted.txt`.
- *Raw:* `.journal/day-review-20261011/fused2/data/hx1-20261126/` (B, stages, A) and `data/hx1r2-20261127/` (replicate 2).
- *Cost:* Leonardo 71.0 A100-h (B rounds 22.0, stages 49.1; cap 120). Galvani 110.7 A100-h (replicate-2 rounds 19.7,
  stages and A 91.0; cap 140). Model calls 4.60 USD (B) + 3.67 USD (replicate 2) = 8.27 USD (caps 25 + 15, total 40).
- *Round 4 second look:* read out on November 28 after the Leonardo re-login (`readout-r4-second-look.txt`); finding 5.

## What we learned

1. **At four hours, steered-r14 stays ahead of S2fTX on Round 4, but the gap to the leaders stays at about 0.3.**
   - *At 240 minutes:* steered-r14 averages −0.616 on the ten Round 4 cases (Galvani). Against the matched Galvani
     S2fTX + lib-v4 control it is 0.105 deeper (CI −0.165 to −0.008, deeper on 3/4; the control compiles on only four
     of the ten topologies there). Against Leonardo's H2H ctl curves it is 0.059 deeper (CI −0.115 to −0.011, 9/10;
     cross-cluster, labelled). It trails seament by 0.32, asuka by 0.30 and wzyfromhust by 0.29 (0/10 each).
   - *Earlier marks are empty by construction:* the module spends the first half of any budget on the 10-frequency grid,
     so at four hours its first full-fidelity merit comes at about 7,370–7,450 s, just after the 120-minute mark.
     The four-hour run therefore says nothing about early depth; the 30-minute runs do.
2. **On fresh topologies, S2fTX on its own 30-minute schedule is as deep as every HX1 method except one.**
   - *Leonardo, all methods on all ten fresh topologies at 30 minutes:* ctl −0.495, steered-r14 −0.456,
     ext-long −0.441, ext-steered −0.404, long-r12 −0.308. Steered-r14 trails ctl by 0.039 (CI −0.021 to +0.104,
     deeper on 5/10). The 0.14 lead on Round 4 was against S2fTX's four-hour schedule read at 30 minutes; against a
     control scheduled for 30 minutes it disappears.
   - *Galvani table:* the same ordering for steered-r14 and long-r12 (steered-r14 deeper than long-r12 on 10/10, by 0.12).
3. **Twenty more rounds moved the development score a little and the held-out score not at all.**
   - Long arm: best development score −0.509 (r12) → −0.523 (r40), all refinements of its own halving ladder; it tried
     two new families (CHART, QN) at rounds 21–24, both worse, and returned to multi-fidelity (dominant share 57 %).
   - Steered arm: −0.537 (r14) → −0.549 (r25). The controller sent it to explore six times in rounds 21–40; every
     explore round scored worse than the incumbent, and family coverage stayed at 12. Dominant share rose to 50 %.
   - *On fresh topologies:* ext-long is level with steered-r14 (+0.015, CI −0.023 to +0.051) and ext-steered is worse
     (+0.052, CI +0.006 to +0.108, deeper on 2/10). Development gains of about 0.01 were selection on two cases.
4. **The second replicate reverses the arm ranking and produced the deepest early method so far.**
   - *Development:* replicate-2's long arm reached −0.650 (r16) and its steered arm −0.450 (r09, a resonance-offset
     chart); in replicate 1 it was −0.509 and −0.537. Coverage: the long arm covered 6 families (replicate 1: 4) with a
     dominant share of 35 % (60 %); the steered arm again covered 12, with CHART dominant at 30 %.
   - *Fresh topologies, Galvani, 30 minutes:* rep2-long (`cands/followup/rep2-long.py`, c4e591e3…) averages −0.627.
     It is deeper than steered-r14 on 10/10 (−0.174, CI −0.242 to −0.112), deeper than long-r12 on 10/10, and deeper
     than the matched Galvani control on 4/5 (−0.078, CI −0.142 to −0.021). At 15 minutes it averages −0.474. Rep2-steered
     is level with steered-r14 (−0.435).
   - *Mechanism:* it compiles the 10-frequency engine first, screens all ~1,160 locked transplants on it, then runs a
     long low-fidelity Adam phase with one full-fidelity step every 24 steps and a periodic refresh of survivors. Unlike
     steered-r14 it records full-fidelity merits throughout, so its schedule does not hide early depth.
   - *Arms:* "steered generalises, long-context narrows" does not hold. With two replicates per arm, the better arm
     differs by replicate, so the arm comparison stays descriptive.

5. **Round 4 second look (Leonardo, 30 minutes; Round 4 was looked at once before, so this is secondary).**
   - Rep2-long averages −0.561, the deepest of all HX1 methods on Round 4: deeper than steered-r14 on 9/10 (−0.089,
     CI −0.153 to −0.040), level with seament (−0.096, CI −0.306 to +0.118, 5/10) and 0.33 behind asuka (0/10). At
     15 minutes it reaches −0.394, 0.08 deeper than H2H ctl (8/10) and 0.48 behind asuka.
   - Against H2H ctl every new best looks deeper (rep2-long −0.229, ext-steered −0.124, ext-long −0.082), but that
     control is S2fTX's four-hour schedule read at 30 minutes; finding 2 shows the gap shrinks against a 30-minute
     schedule, so these numbers overstate the lead.
   - Ext-steered (−0.456) and ext-long (−0.415) are level with or behind steered-r14 (−0.472), consistent with the
     fresh set. Rep2-steered reaches −0.416.

## What it means

- **Coarse-grid screening plus long low-fidelity descent is the one lever with a fresh-topology effect.** Rep2-long
  is the first method that beats S2fTX on held-out topologies at its own horizon, by about 0.08 at 30 minutes.
  It still sits about 0.27 behind asuka's Round 4 level at 30 minutes (different topologies and hardware; not a paired
  comparison).
- **Steered-r14's Round 4 lead was a schedule artefact at 30 minutes and a small real lead at four hours.** It does
  not change the gap to the leaders.
- **More rounds of the same harness are not worth buying.** Rounds 21–40 cost 22 A100-h and 4.60 USD for no held-out gain.
  A second replicate cost about the same and found the best method, so variance between runs matters more than run length.

**Next.** The rep2-long confirmation (Round 4 at 30 minutes and four hours against a control on its own schedule) is
part of the separate GS1 campaign.

**Limits.**
- Rep2-long was selected on two development cases and tested once on ten fresh topologies; one run per case.
- The Galvani control exists on only five fresh and four Round 4 topologies because S2fTX hangs in warmup on Galvani
  for the rest (8 or 16 CPUs alike); those comparisons have n = 4–5. Cross-cluster pairs are labelled and not pooled.
- Our clock includes engine construction and compile; the S2fTX control's curve starts at its first evaluation.
