# EXP099: physical features for cross-topology prediction

User authorization September8: one temporary third GPU lane, at most one total
GPU-hour including setup and evaluation. Exact target Galvani/gfh527/gehler,
a100-galvani, normal QOS. One A100-PCIE-40GB. Fresh infrastructure smoke max5min;
science max55min,4CPU16G. No automatic third-lane successor. EXP098 stays frozen.

Question: do simple physical parameter encodings improve a small surrogate's
predictions on a held-out optical topology? This is not a learned optimizer,
a PINN residual solver, or an initial-design generation experiment. The user's
broader objective is a physics-informed search strategy across unseen landscapes.

Data: public corpus SHA149f6aac17aff2e33750b4e1b6cebd3cef1c39d47ae49a3a7ed77315cb7838a7.
Four largest topology groups by count, lexical tie-break, selected without loss.
First two train (4823 designs), third validates (1585), fourth tests (1397).
All recorded parent links are checked to stay within topology. No topology or
ancestry crosses splits. Original failed same-topology provenance-split audit
is retained in run_data/exp099/prepare.log; it launched no GPU job.

Input roles are explicitly aligned by component/property and coupled roles.
Schemas use public topology metadata, including held-out topology, without any
Objective evaluation. Bounded parameters are projected only within the existing
2e-12 normalized tolerance; corrections counted. Power-port mappings must match
exactly. Targets: stored50-frequency quality and log1p(max power / physical limit)
for hard, soft, detector groups, reconstructed from stored carrier powers.
All selected rows are feasible optimized designs, not an unbiased search-space
sample. This cannot train or validate infeasibility detection or initial-start
quality directly. Training topology coverage is only two; test only one.

Controls: training mean and ridge, ridge strength in0.1,1,10,100,1000 selected
only on validation. MLP normalized role values/masks plus topology one-hot versus
same inputs augmented with sin/cos of degree-valued tuning/angle, square roots
of reflectivity/complement, log1p normalized mass/length/power. These are explicit
physical feature hypotheses, not exact whole-system symmetries or field residuals.
Both MLPs have128,128 hidden GELU units and4 outputs, AdamW0.001/weightdecay0.0001,
batch256, at most500epochs, validation early-stop patience80, seeds99001/2/3.
Train-only normalization. All model checkpoints fixed before test evaluation.
Test labels cannot select hyperparameters or seeds. Train/eval wallcap1800seconds;
setup max960seconds; bootstrap child max2100seconds; Slurm total55min is final.

Report every seed, validation choice, actual training/allocation time, model
parameter counts, quality/power MAE, RMSE, quality Spearman and selected decile's
actual stored quality. Preserve raw test predictions and all trained checkpoints.
Provisional follow-up gate: each physical-feature seed quality and mean power
MAE improves at least10% versus both ridge baselines and mean; quality Spearman
at least0.5; median physical quality MAE at least5% below median raw MLP. Otherwise
this implementation is inconclusive/negative; no automatic model enlargement.
A positive result only supports a later exact-evaluation proposal-ranking test
against an equally funded reference, never submission promotion.

Freeze source manifest/archive, prepared-input SHA, seeds and identity before
submission. Runtime probe must require exact GPU class and pin dependency versions.
Use versioned Slurm controller, held identity readback, own-smoke afterok and
resilient observer. Fetch all raw/model/runtime/controller/accounting bytes and
verify remote/local hashes before exact successful deployment-root cleanup.
Preserve failed roots and nonce tombstones. No cloud resource replacement,
released-job cancellation, Codabench modification, push or confirmation-budget use.
