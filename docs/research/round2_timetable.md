# Round 2 timetable — September 6, 09:27 CEST

All times CEST. Planning targets, not scheduler reservations. Future campaigns
are not submitted; source/assets/runtime feasibility and launch authorization
remain required. One GPU for long campaigns. Existing two-hour overlap ends with
EXP089. Queue or integration delays consume development slack before confirmation.

| Window | Work | Science GPUh |
|---|---|---:|
| Sep6 now–09:45/10:00 | Active EXP089 job2849921: final single tail; hard end10:07:45 | Already allocated |
| Sep6 now–10:35/11:00 | Active EXP082 job2847257: final relay arm; hard end18:43 | Already allocated |
| Sep6 morning–16:00 | Pin rank4/rank14 public recipes, assets and native semantics; local checks and budgeted GPU operational gate before full comparison | Up to2 operational |
| Sep6 16:00–Sep7 18:00 | Public rank4 recipe, rank14 recipe, exact submission48; two fresh development topologies, four hours each; allow2h setup | 24 |
| Sep7 18:00–Sep8 12:00 | Conditional: strongest reference versus one evidence-backed change on two fresh development topologies; or reference versus control on two more topologies if reference is uncertain | 16 |
| Sep8 12:00–22:00 | One four-hour pair on H100 if access/runtime ready; otherwise an exact repeat of the key development comparison to measure variability | 8 |
| Sep8 22:00–Sep9 18:00 | Analysis, delayed work and decision buffer; freeze one candidate and comparator by18:00 | No automatic extra runs |
| Sep9 18:00–Sep11 14:00 | Five untouched candidate/comparator pairs, four hours each;40h science plus4h setup allowance | 40 |
| Sep11 afternoon–Sep12 noon | Independent scoring, artifact/package verification and review-ready submission | No new tuning |
| Sep12–Sep13 13:59 | Approved upload and submission verification with time to resolve packaging issues | — |

Record actual start/end per allocation; do not promise the provisional slots.
Deadline Sep13 13:59 is the portal observation from Sep4; recheck before upload.

Decision rules: unchanged public methods are the first comparison, not isolated
pieces. All result-producing work must be inside the allowed scoring clock.
Use identical topology panels and hardware, counterbalanced arm order, original
public initialization semantics and explicit source attribution. Measure curves
at1h/2h/4h without adding short evaluation campaigns. Rank4-associated code must
not silently become a reduced-chain implementation if A100 memory is insufficient;
report the incompatibility and resolve it explicitly.

A two-topology win only selects further investigation. If the public method
has a clear advantage, it becomes the reference. Test at most one modification
(reset/branching only if current evidence supports it), not another broad sweep.
If evidence is mixed, spend the16h block validating the baseline, not inventing
another variant. Final untouched evaluation compares the selected candidate with
the strongest established eligible reference; retain the stronger validated
artifact when an improvement does not hold. No tuning on confirmation outcomes.

Park EXP087's population-only sweep, standalone reset-frequency sweeps, and
meta-controller training this week unless new evidence invalidates this plan.
Full frozen protocols and source hashes precede launches. This document grants
no new GPU launch, cancellation, public upload or submission modification.
