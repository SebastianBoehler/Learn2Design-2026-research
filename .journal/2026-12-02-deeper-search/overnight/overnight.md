# December 2–3 overnight deeper-start research

Started 23:09 Berlin on December 2. Research window closes with the scheduled 07:30 Berlin December 3 readout. Preserve existing DX1 and GM1 jobs. The reference target for an eventual independent four-hour trial is −0.935 archived mean feasible loss. Current studies are diagnostic.

## Original panel complete

Ferranti 528717, Galvani 3190769 and Leonardo 65979028 all finished with exit 0:0. Terminal, result, checkpoint, endpoint and source hashes validated against the allocation receipts. Every case failed the preregistered replay gate. Neither slope rescue nor reject headroom cleared the original promotion criteria. The raw Ferranti 0.231 all-pool advantage lacks validated repeatability. Do not treat it as a causal shortlist effect. [Panel readout](../panel-readout.json) · [Frozen rule](../protocol.md)

## Work started

- **Numerical replay.** Leonardo job 65980394 and Ferranti job 528723 run the same checkpoint in default and deterministic XLA modes, with 32 subsequent Adam updates and two identical-state replicates per mode. Each one-GPU allocation is capped at 35 minutes. Both started by 23:13 Berlin. Ferranti's fresh zero-Objective smoke 528722 passed and its result hash was verified before release. Both runtime headers and job ledgers are retained on cluster. Default and deterministic modes run in one Slurm allocation, with independent Python processes and on-node result validation.
- **Optical positive-control correction.** The stock CPU audit tested 56 radius, power and direction combinations per topology. Both controls found feasible joint offsets with a 1% laser reduction. c1 needed 0.0001° and c3 needed 0.000001° in the first coordinate of the fixed joint direction. The normalized joint-versus-sequential fit started locally after both receipts became available. Counts and terminal result are in its log and two adaptive-fit JSON receipts.

## Follow-through

Codex checks were registered for 23:45 December 2, 02:15 December 3, and 07:30 December 3, all Berlin. Check completion with the recovery script after reading the ML Cloud contract. Use the original readout.py for the complete original panel and readout_trace.py for the complete numerical diagnostic. Preserve failure logs even if a compiler mode cannot run. A short deterministic pass needs a separate longer repeat before advancing a shortlist. If precision remains unstable, use fixed-state stock probes and establish how much variation comes from the first evaluation versus optimizer updates. A local optical fit must establish a feasible gain under the same point and loss rule before designing a blind experiment.

[Replay protocol](replay-protocol.md) · [Radius audit](radius-protocol.md) · [Matched correction](adaptive-fit-protocol.md)

## Blind cap-aware template search

Local CPU panel started December 2 at 23:20:53 Berlin. Three outcome-exposed development topologies (c2, c8, c9) use exact archived DX1 templates and stock scoring. Search uses only the template and measurements. Compare a quantum-noise-to-transfer target with direct stock-loss ranking at equal probe budget, then apply identical stock-loss refinement. Complete-case readout and independent verification of candidate and retained vectors are scheduled for December 3 at 00:20 Berlin. [Frozen protocol](blind/protocol.md) · [Worker log](blind/worker.log)

Both 32-update GPU diagnostics finished and verified. Default mode diverged on the first gradient call, before any optimizer update. With deterministic XLA operations the two within-GPU repeats matched on all 32 updates on both GPUs. [Verified readout](replay-trace-readout.md)

At 23:26 Berlin, c2 finished and c8 stopped at setup. Stock detector power was 0.018646 W after the nominal projection, above 0.01 W. A common setup-only sweep found a feasible c8 start at 0.009413 W. At 23:28 the recovered c8 run started under its own protocol and output name. Frozen c9 ran once after the c8 halt. [C8 recovery](blind/c8-recovery-protocol.md) · [Calibration receipts](blind/c8-cap-debug.json)

The amended blind panel closed at 23:37 Berlin. The December 3 scheduled check reproduced all nine stock losses exactly on CPU. Guided minus control averaged +0.007065, with zero of three cases clearing the 0.03 advantage threshold. The best candidates trailed the retained finals by 1.584182 to 4.142698 loss. The original gate remains incomplete. The blind test required no further readout or fresh-topology protocol for 02:15. [Blind readout](blind/readout.md)

## Alternate route and fuller protected-selection test

Three alternate routes were submitted across Leonardo, Galvani and Ferranti. A separate Leonardo job will check the earlier apparent rejected-row opportunity with deterministic operations over the full 250 updates. The route and selection readout is set for 01:30 Berlin. [Exact launch record](routes/launch.md)

## 23:45 scheduled check

The observer ran the registered recovery script from 23:46:58 to 23:47:01 Berlin
with no-clobber recovery and checked all five terminal accounting rows. All were
`COMPLETED 0:0`. The original and diagnostic scripts regenerated byte-identical
readouts. The original gate stays closed on all three cases. Ferranti's apparent
all-pool gain is 0.2305 before accounting for failed repeatability.

| Job | Slurm elapsed |
|---|---:|
| Ferranti 528717 | 13m 10s |
| Galvani 3190769 | 8m 19s |
| Leonardo 65979028 | 8m 57s |
| Ferranti 528723 | 8m 37s |
| Leonardo 65980394 | 8m 54s |

At step 50 the default runs still have identical logits. Feasible losses already
differ by 8.63e-11 on Ferranti and 1.57e-10 on Leonardo. Maximum row-relative
gradient differences are 2.32e-9 and 7.06e-9 respectively. The evaluator's first
value-and-gradient call is the earliest observed difference, before Adam. The
first logit difference occurs at step 51. The deterministic traces match on both
GPUs through all 32 updates. The longer matched plan accounts for Leonardo
65983766 and the untested reversed audition order.

Receipt checks reproduced the radius choice from all 56 perturbed points per
case and traced the fits to the exact radius receipts and archived endpoints.
Both fits passed at 64 probes per arm. The best feasible points recovered
99.87–99.93% of response error and stayed within +0.000020 loss of their scaled
reference. Joint fitting had lower residual on c1 and sequential fitting on c3.
This establishes local response recovery from a feasible perturbation. The 1%
laser reduction raised the zero-offset loss by 0.12669 on c1 and 0.03758 on c3
relative to the full-power archived references. The fit therefore recovers a
response around the scaled operating point and leaves the blind-start question
open. The radius scans took 60.45 s and 57.33 s, and the four fit arms took
56.83–66.14 s each.

[Recovery log](recovery-20261202T234658+0100.log) ·
[Original panel recheck](panel-recheck-20261202T234718+0100.json) ·
[Diagnostic recheck](trace-recheck-20261202T234718+0100.json) ·
[Local receipt recheck](local-fit-recheck-20261202T234759+0100.json) ·
[Longer matched plan](matched-repeat-plan.md)

The check finished around 23:54 Berlin, about seven minutes after recovery
began. `make audit` took 5m 10s and reproduced the same four test failures as
the 23:21 audit, with 2,864 passing and four skipped. Independent artifact,
provenance and campaign checks passed, as did compilation. No additional cluster
jobs were launched for this check.

[Repository audit](scheduled-audit-20261202T234844+0100.log) ·
[Artifact checks](scheduled-artifact-20261202T234936+0100.log)

## 00:22 protected-selection follow-up

Step-20 and step-50 measurements selected four challengers at early ranks 60, 19, 38 and 77. The twelve protected rows match the frozen audition incumbents exactly. The new slate was frozen while the deterministic full-pool continuation was still running. Its results require the 0.001 repeat and canonical gates. The combined route and selection readout moved to 00:50 Berlin. The 02:15 experiment checkpoint and 07:30 morning readout remain scheduled.

By 00:22 Leonardo c2 and Ferranti c9 had completed their matched early cutoffs. The c2 alternate stock score beat its matched original route at 875 updates but remained shallower than the retained c2 design. Ferranti c9 had the opposite route result at 450 updates and also remained shallower than its retained final. Galvani c8 and Leonardo long replay were still running. [Protected selection](protected-selection/protocol.md) · [Frozen slate](protected-selection/f4-c1-slate.json) · [Leonardo independent stock check](routes/leonardo/case-stock-check.json) · [Ferranti independent stock check](routes/ferranti/case-stock-check.json)

## 00:46 full-route interpolation

The prior alternate-template route batch completed short of its 2,500-update horizon. Leonardo long replay 65983766 timed out after finishing both audition repeats but before retaining the full-pool result. No shadow shortlist evidence is available from the failed job. The next three-cluster panel uses starts between two strong retained power routes, with parent-neighborhood controls, and charges matched work at a shorter fixed screening horizon. [Launch](route-interpolation/launch.md) · [HX6 coordinator handoff](hx6-handoff/handoff.md)

## 00:52 alternate route and replay readout

CPU stock scoring confirmed all 36 vectors from the three successful route
jobs. The alternate led on c2 and c8 at their achieved cutoffs and trailed on
c9. All three stopped between 450 and 875 matched updates per start, so the
2,500-update advancement gate was ineligible. Both arms on every topology
trailed the retained design. Exact remote readback confirmed the Leonardo
replay timeout, missing full-pool result and matching frozen checkpoint hashes.
The protected slate remains unevaluated. The separate interpolation panel has
its own 03:30 Berlin readout. [Paired readout](routes/readout.md) ·
[Exact-job receipt recheck](routes/receipt-recheck.json)

## 00:54 alternate source coverage check

A local 27-call stock check evaluated geometry-selected commit branches and
atlas endpoints on c2, c8 and c9 with zero optimizer updates. All 24 selected
designs were feasible. Twenty-one had low hard-power share overlap with the
retained final, and none of those 21 came within 0.10 loss. This measures
source coverage at admission. Refinement stays open. The scheduled checks at
02:15, 03:30 and 07:30 Berlin already cover the overnight handoff and
interpolation results. [Coverage readout](alternate-source/readout.md)

The 00:59 repository audit reproduced the same four failures as the prior
scheduled audit, with 2,864 passing and four skipped. Artifact, provenance,
campaign and separate compilation checks passed. [Audit log](routes/scheduled-audit.log)

## 02:15 scheduled check

The exact five registered jobs rechecked as `COMPLETED 0:0`. The no-clobber
recovery returned zero. The original, diagnostic and local-fit readouts were
byte-identical to their 23:45 rechecks. The five one-GPU allocations totaled
47m 57s. The original three-case repeatability gate stays closed. An independent
trace verifier checked source and checkpoint hashes, runtime headers and all
132 trace rows. It reproduced the first default gradient difference at step
50 and the first logit difference at 51. The deterministic pair matched through
step 82 on each GPU. Leonardo 65983766 retains its terminal timeout and lacks
the full-pool result. The local 250-update plan freezes all four orders,
output retention, and the 22 exact source dependencies. The source and state
bundle does not include a qualified deployment worker.

The local stock experiment used 45 objective calls plus 45 auxiliary optical
simulations (83.56 s summed case time). Reducing power by 1% admitted no
additional neighbor at 0.0001°. C2 and c8 gave feasible nominal-power loss
improvements of 0.02274 and 0.00765, respectively. C8 and c9 stayed
ill-conditioned after halving the radius. The two positive controls again
passed the radius-calibrated fit rule. A separate blind protocol freezes
joint response fitting, sequential fitting and direct stock-loss search at
equal probe counts. It has no execution result. This check launched no GPU
work and made no submission or push.

[Recovery](check-20261203T021533+0100/recovery.log) · [Independent replay check](check-20261203T021533+0100/independent-trace.json) ·
[Local confirmation plan](check-20261203T021533+0100/long-confirmation.md) · [Frozen source and state](check-20261203T021533+0100/long-confirmation-inputs.json) ·
[Optical readout](check-20261203T021533+0100/optical-readout.md) · [Blind fit protocol](check-20261203T021533+0100/blind-fit-protocol.md)

The frozen source bundle initialized the exact 187-parameter topology and
step-50 input on CPU without evaluating a batch. The preflight caught a grid
catalogue missing from the historical dependency manifest. The local bundle
includes it from the commit matching all 19 archived evaluator files. Its
historical deployed hash is unavailable. GPU runtime qualification remains open.
[Local preflight](check-20261203T021533+0100/long-local-preflight-recheck.log)

The check ran from 02:15:33 to 02:24:21 Berlin on December 3
(8m 48s). `make audit` reproduced the same four existing failures,
with 2,864 passing and four skipped. Independent artifact, provenance, campaign
and compilation checks passed. [Audit](check-20261203T021533+0100/audit.log) ·
[Artifact checks](check-20261203T021533+0100/artifact.log)

## 03:30 route-interpolation readout

Leonardo 65988778, Galvani 3191579 and Ferranti 529483 completed with exit
`0:0` and reached 350 matched updates. The CPU stock evaluator confirmed all 36
candidate endpoints and six unmodified parents feasible. The best
interpolants trailed the retained best parents by 1.167, 0.915 and 1.167 loss,
respectively. Every parent-neighborhood control also trailed its retained
reference. The paired gate passed on zero of three cases. Exact scheduler
accounting, terminal, runtime, result and logs are retained. The existing
07:30 Berlin report can use the completed readout.
[Stock scores and receipts](route-interpolation/readout.md)

## 07:30 morning closeout

The window closed after 8h 21m. All six scheduled checkpoint deliveries were
verified. The morning recovery attempts could not connect to ML Cloud or
authenticate to Leonardo. The last successful accounting for the five exact
jobs remains the 02:15 readback. Local validation reproduced the original,
short diagnostic and radius-fit readouts. No policy advanced to the
1,200-second BASE screen. [Morning summary and receipts](morning.md)
