# EXP100: bounded inputs and physical encodings across topology groups

September8 user explicitly permits sparse third-lane follow-ups up to30–60min.
This ONE follow-up requests a fresh5min smoke and25min science maximum,1A10040,
4CPU16G, Galvani/gfh527/gehler,a100-galvani,normal. Includes setup and evaluation;
no job chaining or automatic third-lane successor. Existing EXP098 stays frozen.

EXP099 diagnosis: standardized held-out topology features reached absolute100;
51raw validation/35raw test features were effectively constant in training and
changed out of sample. Physical inputs had66/43 such features. This input scale
shift confounds any broad claim that physical structure cannot help. Prior raw
results remain valid for that implementation; do not rewrite its negative gate.

Questions: does fixed bounded input scaling improve transfer relative to that
standardization, and do the physical encodings add predictive value once both
arms have stable input scales? A2x2 controlled ablation holds architecture,
data, optimizer, seeds, sampling, validation, epochs and targets fixed.
Four arms: raw/physical x standardized/bounded. Same128,128 GELU MLP, AdamW0.001,
weightdecay0.0001,batch256,500epochs maximum,validation early-stop80; three seeds
100001/2/3 per arm. Bounded inputs use existing dimensionless bounds and physical
features directly, with maximum absolute value1. Standardized uses training mean
and max(training std,0.01), as EXP099. Physical features are phase sin/cos,
reflectivity square-root amplitudes and normalized log1p mass/length/power.
These are feature hypotheses, not an exact field-equation PINN or global policy.

Freeze28 largest topology groups by count, lexical ties, no loss selection.
Ranks1–16 train,17–20 validation,21–28 test. First four are reused EXP099 development
material; final eight were unused by EXP099 and are held out of this model's
training and selection, not claimed untouched by all earlier corpus research.
All parent links must stay within topology. Exclude and record entries whose stored
carrier-port indexing differs from the canonical topology, before using labels:
their parameter role ordering is unverified. Every group must retain at least50
compatible entries; otherwise stop. Exclusion is contract-based, never loss-based. Train sampling/target normalization,
ridge fitting and validation use equal topology weights. Schema roles from
public topology metadata may include test topology without test labels.
No Objective evaluation during preparation or training; exact port-map matching,
audited2e-12 bound projection, raw50-frequency quality and log1p(max power/limit)
labels. All rows are historical feasible optimized designs, not random starts.
The source corpus and prepared inputs are SHA-frozen before GPU submission.

Baselines: equal-topology training mean and ridge for each arm. Ridge strength
0.1,1,10,100,1000 selected on validation only. Fix every seed's checkpoint and
baseline before opening any test label. Report all eight topology rows and all
seeds, macro/row errors, rank correlation, selected-decile true stored quality,
parameter counts, actual timings and source/input/runtime identity.

Scaling diagnostic passes only if median-seed raw-bounded quality macro-MAE is
at least25% lower than raw-standardized and is lower on at least6/8 test groups.
This isolates scaling under the broader corpus; EXP099-to-EXP100 improvement
alone cannot be attributed to scaling because training coverage also changed.
Physics hypothesis advances only if physical-bounded median-seed quality MAE
is at least10% below raw-bounded and every mean/ridge baseline, wins at least6/8
groups versus raw-bounded, median within-topology Spearman>=0.3, and mean power
MAE worsens by no more than5% against raw-bounded. Report every seed, no cherry-pick.
Otherwise stop this feature implementation for the current pilot window; do not
infer physics-informed optimization in general is disproved or enlarge blindly.
Even a pass requires a separate equally funded exact-evaluation optimization test.

Training/evaluation cap600s, dependency installation480s,venv60s,child720s;
Slurm25min is the final cap. Fresh own smoke afterok, versioned held-submit
controller and resilient detached observer. Freeze source/archive/specs/nonces.
Persist raw predictions, all models, normalization, validation history and probes.
Verify source, input, runtime, recomputed metrics and remote/local hashes plus
exact terminal accounting before successful-root cleanup; preserve failures and
all nonce tombstones. No submission mutation, push or released-job cancellation.

Prelaunch compatibility audit:11610training/257validation/503test designs.
Two entries excluded solely for noncanonical indexing, recorded in input manifest.
Maximum stored detector ratio1.0000000038093086 is retained as float32-label
rounding; historical feasible filtering is not a current-evaluator feasibility claim.
Prepared data SHA7263697c9dd1732802e3a4c47ebc602fa5546731758874b58bfea4638e0a221e.
111focused infrastructure/feature/plan checks passed. No Objective calls.
