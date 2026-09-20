# EXP124: native donor-correlated initial proposals

User authorized immediate scheduling September19. No upload or successor authority.
Scientific specification and schedule: docs/research/2026-09-19-correlated-proposals.md
and docs/research/2026-09-19-48h-proposal.md. This document freezes implementation
details; code/source manifests, exact scheduler identity and raw results remain
authoritative. The prior proposal's calendar is replaced by ASAP after preflight.

Candidate topology seeds411–414 are not fresh merely because they are numbered
next. `prior.json` must certify historical metadata coverage; metadata-only base
and corpus checks on the allocated runtime precede any scoring. Optimizer seeds
170101–170104 and separate proposal seeds171101–171104 map in ascending order.
Reserved1000001–1000005,407and410 are not used. Public3/8 are reused diagnostics.

C modifies only the first1024-candidate native screen:16unchanged donors plus
336draws at each logit sigma0.15,0.4,0.9. Standardize the16donors by sample standard
deviation; columns with deviation≤1e−12 contribute independent unit variance.
K=0.5I+0.5correlation, Cholesky-transform original normal draws. Q additionally
negates zero-based even coordinates. Parent draws/RNG consumption stay unchanged.
No refinement for C/Q; native moments, clocks, LR, selection, archive and kicks.
R is fixed64×24 mixed-clock refinement; S is exact213 scientific method.

Four paired30min blocks: N3/N3,C3/Q3,N8/C8,Q8/N8. Ten paired4h blocks:
C411/N411,N411/C411,S411/R411,N412/C412,C412/N412,R412/S412,
C413/N413,S413/R413,N414/C414,R414/S414. Repeats on411/412 share seeds and swap
lanes. All short runs retain the native nominal14400second schedule.

Diagnostic gate: finite feasible C/N; equal C/Q donor/original-noise/covariance/
parent identities, different transformed noise; C screen cost≤1.15mean N percase;
mean C−N≤0.10and maximum harm≤0.20. Q is descriptive, not a fallback candidate.
Development gate: equal-topology C−N≤−0.02,C−S<0,C−R<0,max native harm≤0.10;
all four leave-one-matched-C/N-pair-out topology-weighted means<0. Nominal pass
but repeat-sensitivity failure is inconclusive and stops before confirmation.
Final: confirmation413/414 C−N<0; combined C−N≤−0.02, each leave-one-topology-out
mean≤0, no native harm>0.10, combined C−S<0,C−R<0. All repeated outcomes count.
Any incomplete/nonfinite required panel fails; no omitted cases, tuning or retries.

One5min/oneGPU zero-objective smoke followed afterok by one47h55/twoGPU allocation:
95.916667allocatedGPUh ceiling,84scoredGPUh. Exact Galvani/gfh527/gehler,
a100-galvani/QOSnormal; scientific lanes each4CPU/32G/A100-PCIE40GB. Before each
panel reserve its complete nominal scoring/transition budget plus terminal margin;
stop rather than shorten4h arms. Unknown execution failure ends the allocation.

Offline dependency choice: reuse the retained, pinned EXP123 virtual environment
read-only, recorded in runtime.json and checked before dispatch and by every
probe/scored runtime gate. No pip/network access inside the science allocation.
Do not delete or mutate that predecessor root. Python bytecode writing and JAX
compilation cache are disabled by the frozen batch script. This runtime dependency
is research infrastructure, not a portable submission qualification.

Persist source/base/fork identities, screen/noise/K/factor/parent arrays and hashes,
phase times, fixed-work gradient prefixes, complete evaluated traces and gate
receipts. Shared source-bound worker/controller validation remains mandatory.
Controller progresses locally without laptop, Internet or heartbeat admission.
The user explicitly removed the old heartbeat; no new automation is created.
No cleanup, cancellation of released jobs, additional allocation or portal change.
