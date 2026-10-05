# What the challenge actually optimizes

Checked September 30 against official upstream commit
`64781a778ba546f83104c3692c343b16feb7eaf1`, committed at 13:28:15 UTC,
and the exact current submission manifest. The public documents changed shortly
before this review; the immutable downloaded snapshot is retained in
[upstream receipt](../../../run_data/review-20260930/upstream/receipt.json).

## Target and legality

For each hidden topology, minimize the best **physically feasible logged loss**
admitted during four hours. The leaderboard averages those ten per-topology
endpoints. Lower is better; valid values can be negative. A no-feasible run uses
the organizer's same-case random-search fallback; it is not silently dropped.
NaN maps to positive infinity. None of the 600 released Round 2 runs used that
fallback in the published release.

At a feasible zero-penalty point, loss is the frequency mean of
`log10(candidate strain ASD / reference strain ASD)`. Thus `10^loss` is the
geometric mean strain ratio. This is not a percentage, detection-volume objective,
or a universal quantum lower bound. Bounds/sigmoid mapping constrain parameters;
separate power/physical checks determine feasibility.

Public problem context, topology, bounds, optimization pairs, donors and
pretrained models may be used before logging. Objective's prescribed warmup is
outside the scored clock. Result-producing calls and raw result getters require
logging; custom compilation, model inference, policy work and submission-owned
observation costs compete with search after logging. Intermediate candidates may
be infeasible. Public gradient/Hessian interfaces are available; their useful
batch size and cost must be measured rather than treated as universal API caps.

The supplied topology remains fixed. Parameters can alter effective optical
paths, but this does not authorize changing the topology or importing a private
simulator into the submitted policy. Private Objective state remains unavailable.

Primary official sources: [submission contract](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/64781a778ba546f83104c3692c343b16feb7eaf1/docs/submission.md),
[scoring contract](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/64781a778ba546f83104c3692c343b16feb7eaf1/docs/scoring.md),
[Objective reference](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/64781a778ba546f83104c3692c343b16feb7eaf1/docs/dfbench/Objective-API-Reference.md).

## Hardware and time are part of the policy

Official runtime is an H100 SXM5 80GB, 16 CPU cores, 128GiB RAM and 40GiB disk;
the overall execution limit is four hours thirty minutes, with four scored hours
after logging. Local campaign runtime/admission rules are stricter, deliberately
scoped research contracts. They must not be mistaken for universal competition
restrictions or evidence that every legal method fits our existing wrapper.

Objective admits results by its recorded post-return time; late calls cannot
improve the scored endpoint. Automatic Objective checkpoints and submission-owned
observer work have different clock treatment. Use retained admitted histories
for scoring; periodic aux timestamps are diagnostic observations.

The published H100 batch measurements (size 3, 50 frequencies) are a specific
benchmark workload, not promised capacities for every topology. Our complete
N/R/S observations used A100 hardware. Their throughput and compilation costs
do not establish H100 behavior. H100 qualification remains unverified here.

## Four boundaries that were repeatedly confused

| Boundary | Actual meaning |
|---|---|
| Official contract | Legal calls, fixed topology, scoring and scored budget |
| Resource authority | The user's permission for exact campaigns/resources; no new compute is authorized by this review |
| Historical campaign gate | A dated research decision rule, including win-count/harm/novelty filters; preserve its verdict without promoting it to competition law |
| Method/diagnostic choice | Chain count, age policy, diversity metric, short screen, observer schedule; test their value under their measured horizon |

The official mean contains no universal win-count or worst-harm veto. Those are
optional risk diagnostics. An influential-case mean improvement is still a mean
improvement on that panel; hidden-case transfer remains uncertain.

Older strict preclock advice was supported by historical upstream wording.
The [Git review](evolution.md) traces the later change and the delay in updating
active instructions. Assess decisions under their dated rule, then remove
superseded advice from current guidance. Do not assign hindsight blame or retain
an obsolete restriction as a timeless safety condition.

## Current artifact and remaining authority

N366 is the submitted artifact identified by
[manifest](../../../submissions/current/manifest.json), ZIP SHA-256
`3a12230a9f149048fdf963b98a527f5e7787a808b8da8e7cba6f6b6b075c2e96`.
The retained portal receipt last says **Submitting**. This review did not inspect
the live portal and does not claim an official Round 3 result. S213 is the older
submission; the adapted S comparator is a separate artifact. R is experimental.

The official final deadline is October 15 AoE, corresponding to October 16,
13:59:59 Berlin. Scientific recommendations do not authorize a replacement
upload. [Official timeline](https://github.com/artificial-scientist-lab/Learn2Design-2026/tree/64781a778ba546f83104c3692c343b16feb7eaf1#timeline).
