# EXP116R: public-panel cache calibration after validator repair

This is a newly frozen revision following EXP116's zero-scoring probe failure.
Original source4bee8d65, all four exact jobs and the failed remote root remain
retained; no original job is resumed or resubmitted. Terminal accounting377GPU
seconds is bound by run_data/exp116/failure-closure.json. The reviewed repair is
within the user's request to test and verify this benchmark and schedule runs.
This revision is not an automatic retry policy for future failures.

CPU reconstruction of an already validated GPU instance396 reproduced the same
base hash and seeds but different diagnostic population/fork byte hashes; see
run_data/exp116/cpu-gpu-diagnostic-identity.json. EXP116 mistakenly required all
these fields to match across CPU and GPU. EXP116R still requires the exact frozen
base/spec/bounds hash and seeds, retains diagnostic fingerprints, and requires
the complete identity to match between the exiting GPU probe and scored GPU
process. It also persists the actual reconstructed identity before validating
it, so any genuine topology mismatch remains observable and blocks scoring.
No optimizer or submitted-package change. Local regression rejects changed bases
and seeds while accepting well-formed backend-specific diagnostic fingerprints.

Authorized by the user's September11 request to verify reuse of released public
topologies, research blind spots and schedule new runs; two GPUs maximum and
work past13:00 allowed. Submission213 remains unchanged.

## Contrast and decision

Run the exact qualified submission213 ZIP on all ten official retired Round1
seed pairs, one-hour prefixes with the nominal four-hour schedule unchanged.
Both allocations repeat official runs1 and2. Then A runs3/5/7/9 and B4/6/8/10.
Twelve scored hours total; each allocation is capped at7h30 plus its own5min
zero-Objective controller smoke, maximum15.166667 allocation GPU hours.
Target Galvani, SSH mlcloud-galvani, usergfh527/accountgehler, a100-galvani,
normal QOS, one A100-PCIE-40GB/four CPUs/32G per allocation. No other resources.
First scored start latest11:30CEST September11; absolute cutoff19:00CEST.
Each next block requires time for every remaining full prefix and600s overhead.

The first two duplicated cases estimate sensitivity of cached prefix scores to
independent allocations. Report signed paired losses at900/1800/3600s, absolute
repeat differences and initial pool/selected-start identities. A repeat spread
over0.03 at1h denies use of a single cached score to support small improvements;
it does not fail the infrastructure or prove all other cases repeatable. With
only two repeats, even smaller spreads cannot justify precise universal bounds.
Cache the first registered occurrence per case (A for1/2); never cherry-pick the
better repeat. Compare with all43historical submissions at matched checkpoints,
labeling A100 versus official hardware/runtime as an unresolved confounder.
No short-run outcome authorizes promotion or submission.

## Validity and stop gates

Before launch, verify the15member ZIP and exact imported scientific modules,
run required Slurm-controller tests and public-panel contract tests, reconstruct
all ten bases with zero Objective evaluations, retain topology/optimizer seeds,
full spec/bounds hashes and diagnostic proposal fingerprints, check donor
nonoverlap and canonical coverage. These are reconstructed public-seed instances;
the official release supplies no base/runtime hashes to prove numerical identity.
Before each arm, an exiting GPU probe verifies matching frozen base, package pins,
evaluator sources, float64/singleA100, numerical correction and donor conditions.
Then a fresh scored process reproduces that identity and runtime compatibility.
The parent remains GPU-free; initialization inside optimize is timed normally.

Persist immutable pre-evaluation runtime/Slurm/source/ZIP/base/fork records,
scored start, full screen arrays, selected starts, correction events and complete
loss/feasibility/timestamp traces. Checkpoint losses include only evaluations whose
recorded timestamps are <= the requested cutoff. Allow <=30s final batch overshoot
for orderly termination, never count overshoot toward the one-hour loss.
Scored failure, invalid provenance or missing feasible endpoint stops subsequent
blocks on both lanes. No automatic retries/replacements. Readiness waits bounded.

## Closure and follow-ups

Resolve and charge the exact prior113/114jobs once before any new launch. Freeze
each fresh nonce/source/archive and live scheduler preflight, submit only through
the held/persisted/verified controller with own smoke afterok dependencies.
Monitor only recorded job IDs. Retain every raw artifact, exact identity/outcome,
terminal accounting and source manifest locally before any cleanup. Successful
cleanup is limited to the exact recorded exp116r-public-panel deployment root;
never clean failed or ambiguous runs automatically. Charge all four exact jobs,
release reservations after verified terminal closure, preserve source/raw hashes.

Research candidates are prospective: evaluate whether initialization ranking
predicts subsequent improvement, and whether the donor truncation loses useful
joint structure. First inspect the cache traces and existing negative results;
do not spend compute on cosmetic repetitions of failed diversity/LR/retention
variants. Shortlist on breadth, absolute gain, overhead and worst harm, retaining
close early losers when later interventions have not activated. Fresh full4h
paired incumbent comparisons are still required for a proposed replacement.
