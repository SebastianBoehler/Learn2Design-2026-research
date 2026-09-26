# September 26 first read: full follow-up and public 427 pair

This is a short endpoint and mechanism read before the requested specialist
review. The frozen [follow-up protocol](../../lab/followup_wave/preregistration.md)
and [fresh-pair protocol](../../lab/fresh_pair/preregistration.md) define the
comparisons. Lower physically feasible loss is better. Every full arm reached
at least 14,400 scored Objective seconds on Galvani A100. These public-case
results are neither the hidden competition evaluation nor H100 transfer.

## Retention and provenance

All 20 registered follow-up jobs and all four fresh-pair jobs ended
`COMPLETED 0:0`, with no registered job in `squeue`. The [follow-up](../../run_data/followup-wave/terminal-accounting-20260926.json)
and [fresh-pair](../../run_data/fresh-pair/terminal-accounting-20260926.json)
accounting snapshots retain their exact IDs and terminal rows. All nine
follow-up full raw directories, its 2,400-second H425 pilot, and both 427 raw
directories passed their source-bound base, clock, curve, method, array and
artifact validators. Their immutable per-arm SHA receipts are under
[`run_data/followup-wave`](../../run_data/followup-wave/) and
[`run_data/fresh-pair`](../../run_data/fresh-pair/). The 12 scored directories
hold 5,011 files totaling 846,877,477 bytes. The matching frozen source
bundles were already local; another 260 allocation, controller, stdout and
stderr files were downloaded and hash-recorded in the
[follow-up](../../run_data/followup-wave/allocation-retention-20260926.json)
and [fresh-pair](../../run_data/fresh-pair/allocation-retention-20260926.json)
receipts. Nothing was deleted remotely.

H425's raw initially failed a local exact-bit replay of four `logit` power
coordinates. The run used SciPy 1.17.1 and local replay uses 1.18.0; the
differences were one or two representable floating-point steps. The local
[audit](../../lab/followup_wave/power_audit.py) now allows at most two steps
only on reconstructed power coordinates, retains exact nonpower and padding
checks, and the full raw validation passes. The scientific source and raw are
unchanged.

## Matched four-hour endpoints

| Public topology | New method | Contemporary controls | Strongest retained complete reference |
|---|---:|---|---:|
| 425 | H −0.010639 | N 0.183048; U 0.391519 | U −0.032796 |
| 423 | F −0.122714 | P 0.394510; U 0.414957 | P −0.253365 |
| 426 | F 0.279631 | P 0.367626; N 0.278762 | P 0.154376 |
| Fresh 427 | U 0.305777 | N −0.003734 | N −0.003734 |

H425 beat its contemporary native parent by 0.193687 and contemporary U by
0.402158, but finished 0.022157 above the strongest earlier U425 result. Its
four scheduled power episodes installed seven feasible improving children.
Its incumbent moved from 0.194106 at three hours to −0.010639 at four.
This supports actual execution and local utility of some power edits; it does
not establish that H is a better complete policy than the retained frontier.

F423 beat contemporary P by 0.517225 and U by 0.537671, but finished 0.130651
above the earlier P423 result. F426 beat contemporary P by 0.087995, yet was
0.000869 worse than contemporary N and 0.125255 above the earlier P426 result.
The F raw verifies the even-exact/odd-perturbed donor-birth rule: 8 exact births
among 15 tickets on 423 and 9 among 18 on 426, with no added simulator calls.
The final-endpoint contrast does not isolate which birth caused a later gain.
The tiny F−N426 difference is especially weak beside the previously observed
same-seed P426 spread from 0.154376 to 0.405114.

On the one public topology reserved before this comparison, U427 finished
0.309511 worse than native N427. Both improved late: U was 0.403247 at three
hours and N was 0.291781, before finishing 0.305777 and −0.003734. This is
one case-specific transfer failure for U, with graph-equivalence closure still
unproved; it does not estimate the hidden ten-topology mean.

The preregistered endpoint gates for H and F are not met against the strongest
retained full-budget references. The supported next step is the user's deeper
raw/persona review, especially lineage, power-child survival, and variability.
No submission change or additional experiment follows from this first read.
