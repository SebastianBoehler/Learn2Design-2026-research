# EXP-055 preregistration: prospective archive-versus-continue selector fork

Frozen before paid execution on 2026-08-18.

## Question and scope

Test whether a fixed observable at the exact incumbent's 60% decision state can
predict whether to continue the complete Adam trajectory or restore the retained
finite-feasible archive and fully reset Adam. This is prospective mechanism
research for a later round. It cannot modify Codabench submission 48.

## Matrix

- Fresh topology seeds: 156, 157, 158, 159.
- Optimizer seed: 55101.
- Prefix: 720 scored seconds, including the incumbent archive reanchor and full
  reset at 240 seconds.
- Shared-state tails: 480 scored seconds each.
- Actions: `archive-reanchor-state-reset` and `continue-full-state`.
- Tail order is counterbalanced by topology parity.

The prefix, complete Adam state, gradient, finite-feasible archive, state features,
base hash, source fingerprint, and fork fingerprint are serialized once. Both tails
must validate and use that exact fork.

## Frozen selector

EXP-047 was the only development data used. At its 60% state, archive reanchoring
won on seeds 113, 116, 120, 121, and 122. A single interpretable split was selected:

`archive` when descent alignment is missing or below 0.25; otherwise `continue`.

On the ten development pairs this selected the correct action in 8/10 cases. The
two errors and one extra archive selection had small absolute deltas; this is a
descriptive development result, not a fitted performance guarantee. No EXP-055
result may alter this threshold.

## Evidence and reporting

Every existing row is reusable only after exact validation of experiment, stage,
topology seed, optimizer seed, arm, prefix/tail clocks, source fingerprint, base
hash, fork fingerprint, finite loss, and strict-clock flag. Report every pair,
action accuracy, mean/max oracle regret, and means for selector, always-archive,
and always-continue. There is no promotion gate and no submission mutation.

Raw JSON and checkpoint manifests are authoritative. W&B is deferred until after
all scored outputs persist and cannot block execution or summary generation.

## Operations

Use one exact secure `NVIDIA A100-SXM4-80GB` pod, private image
`runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404`, network volume `z4dv28i980` at
`/workspace`, and a hard two-hour provider auto-stop. Sync and hash each row and
fork checkpoint before advancing. Stop only the exact provisioned pod in `finally`.
The user explicitly approved proceeding on 2026-08-18 after being informed that
the projected final account balance would fall below the former $4 reserve.
