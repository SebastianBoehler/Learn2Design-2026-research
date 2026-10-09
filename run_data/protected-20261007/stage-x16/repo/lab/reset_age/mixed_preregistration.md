# EXP109: fixed mixed correction timing against native rank4

September10 user explicitly requested new runs immediately, under the objective
of outperforming the rank4 approach. This is a newly authorized development
campaign following EXP107's failed all-reset gate. It does not reopen EXP107
or qualify its candidate for the unlaunched EXP108 confirmation.

## Fixed hypothesis and comparison

Keep the native16chains, two8-slot demes, donors,1024screen,16selected starts,
within-deme selection, kick schedules, LR decay, moment clearing and global RNG.
Only bias-correction timing differs. In the candidate, even slot indices
0,2,4,6,8,10,12,14 use age since their last moment clear; odd slots retain native
global-step correction. The assignment is fixed throughout the run, including
after selection and donor replacement. Both demes therefore contain four of
each policy. No adaptive policy selection or tuned mixture fraction.

The hypothesis is that a single native-budget population preserving both
post-reset transients can outperform a homogeneous native population. EXP107's
opposite topology effects motivate testing this, but do not prove a portfolio
gain. Shared proposals, culling and limited chains can defeat that hypothesis.
This is an attributed application of Adam/local-clock principles to the public
recipe, not a claim to invent either or authenticate its ranked submission ZIP.

Compare `rank4_mixed_age` versus symmetrically instrumented `rank4`:

- Topology387: mixed then native; optimizer93301, proposal93401.
- Topology388: native then mixed; optimizer93302, proposal93402.
- Each arm starts from scratch and scores14400seconds on the original full4h
  schedule. Both arms for one topology use the same allocation/environment.
- Public zero-evaluation base metadata and prior-use/corpus exclusions must be
  recorded before freezing source. Fixed seeds may not be silently substituted.
- Entire initial1024candidate pools and16selected starts must match within pairs.
  Preserve full source/archive, base, fork, runtime and separate seed identities.
- Both selections and scheduled-kick recovery, finite updates, mixed slot mask,
  original no-reset arithmetic tolerance1e-14 and<=.01s added update cost must pass.
  Preserve numerical timings on the actual GPU. No resume or shortened arms.

## Decision and bounded resources

Development gate remains both candidate-minus-native deltas<0 and mean<=-0.02,
with all four full valid endpoints. n=2 is development, not broad confirmation.
No efficacy stop based on partial curves, failed-job retry or third GPU.
A failure preserves evidence and stops this candidate's advancement.

Exact target: SSHmlcloud-galvani, clustergalvani, usergfh527, accountgehler,
partitiona100-galvani, QOSnormal. Two one-GPU/4CPU/32GB allocations capped8h45,
each with its own5minute smoke.16scienceGPUh;17.666666667allocationGPUh ceiling.
This new authorization spends additional development compute. The user's later
September10 instruction also authorizes evidence-directed follow-ups on two GPUs
through Friday morning. Each successor still needs its own fixed hypothesis,
source, seeds, budget and gates before evaluation. The original20hour confirmation
schedule is not claimed still feasible; its reserved panel is not a rescue set.

Freeze private, unique `exp109-mixed-development387-*` and
`exp109-mixed-development388-*` roots below
`/mnt/lustre/work/gehler/gfh527/learn2design`. Use the versioned held-submit
controller and persist exact returned identities before release/monitoring.
No cloud mutation before local tests, frozen evidence and live preflight pass.

Latest first scoring Thursday11:00CEST; latest second15:30CEST. The absolute
Friday07:00CEST deadline and per-arm4h30 cap remain. Starting near09:00 implies
complete pairs near17:15. The prior20hour confirmation cannot follow and still
meet Friday07:00; further validation requires a separately frozen decision under
the user's continuing two-lane authorization.
Reserved1000001–1000005 remain forbidden for development/donors. No official
submission change is authorized.

Cleanup only these successful exact roots after all raw/source/controller/
observer/log/accounting evidence is retained and validated, with fresh queue
exclusion. Preserve failed roots and nonce tombstones. Charge each allocation
once under the shared usage lock, then release only its matching reservation.
Update the sole heartbeat to these exact identities; the old09:00pause instruction
is superseded by this newly authorized active campaign. Never revisit deleted
EXP107 or earlier closed remote roots.
