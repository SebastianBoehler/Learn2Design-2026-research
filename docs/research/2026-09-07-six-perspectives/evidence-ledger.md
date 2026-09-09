# Evidence ledger and retrospective corrections

Local research snapshot, September 7, 2026. Canonical checkout:
`/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026`.
This worktree was advanced from `fe5e708` to published `fb2ab26` during review;
ignored canonical evidence was read in place. No canonical research files were
overwritten. Root `.journal/` and `.learnings/` were absent; the historical
laboratory journal is `.weco/overnight_a100/journal/`.

## What was independently checked

[audit_local_evidence.py](audit_local_evidence.py) uses standard-library Python,
imports no evaluator, runs no Objective calls and makes no remote connections.
For each of six retained allocations it checks the source archive against the
deployment SHA256 and every file member against its source manifest. It loads
only the inspected protocol/phase/analysis modules from that allocation and
reproduces its own stored result validation. Raw, probe and validation bytes
are checked against the retained heartbeat hash manifests. It also independently
computes accepted finite-feasible minima from events completed by 14,400 seconds.

Result: **13 completed arms validated**, including the 12 reference-matrix arms
on 377–380 and the unpaired rank-4 arm on 381. Both EXP096/097 frozen comparator
manifests match the audited source, base/seeds/identity, first evaluated batch,
raw hash and endpoint. This verifies retained local bytes; it does not establish
current scheduler state, replay determinism or a new hidden-score result.

Reproduce from the worktree root:

```sh
python3 docs/research/2026-09-07-six-perspectives/audit_local_evidence.py \
  /Users/sebastianboehler/Documents/GitHub/Learn2Design-2026 \
  docs/research/2026-09-07-six-perspectives
```

Machine-readable outputs: [all row identities](evidence-rows.jsonl) and
[paired summary plus authority-file hashes](evidence-summary.json).
All numbers below are derived; the raw files identified there remain authoritative.

## Completed four-hour comparisons

Lower loss is better. Each row is one development topology, not three independent
topology samples. Delta is native rank-4 minus submitted control.

| Topology | Optimizer / proposal seed | Control | Rank14 | Rank4 | Delta |
|---|---|---:|---:|---:|---:|
| 377 | 92101 / 92201 | 0.3827440720 | 0.3643234380 | 0.1757889030 | −0.2069551690 |
| 378 | 92102 / 92202 | 0.4687805026 | 0.3764523743 | 0.2916713265 | −0.1771091761 |
| 379 | 92103 / 92203 | 0.6743919224 | 0.7725300544 | 0.4205837999 | −0.2538081225 |
| 380 | 92104 / 92204 | 1.8325812339 | 0.5589148144 | 0.1904541350 | −1.6421270989 |

Paired mean **−0.5699998916**, median **−0.2303816457**. All leave-one-topology-out
means are negative; removing 380 gives **−0.2126241559**. That reduces concern
that the sign depends entirely on the largest rescue, but is not an uncertainty
interval or a prospective test. Three methods, many evaluations and four observed
wins do not become twelve independent comparisons or a leaderboard probability.

Raw rank-4 counts are 89,912 / 84,656 / 80,368 / 84,976. Their final incumbents
first occur at approximately 235.83 / 239.43 / 239.92 / 237.23 scored minutes.
An earlier useful loss is possible; these times concern the final minimum.
The completed 381 rank-4 endpoint is **0.1829405292**, 83,120 evaluations;
its absent paired endpoint is excluded from the table and statistics.

Native initial screening logs 1,024 evaluations in 163–183 seconds on 377–380,
about 1.13–1.27% of four hours. These rounded phase durations are not a profiler.
Screening can repay that cost through improved starts; no equal-budget removal
ablation has measured its contribution. Per-chain update depth falls when the
single GPU supports more positions, even as total evaluations increase.

## Artifact identity and comparator limits

| Object | Exact identifier / qualification |
|---|---|
| Submitted control source | SHA256 `97e45c58c4a5137b04920aaa53e6db0f80ec70ba886aa5d68b871ddc7c8a44c8` |
| Submission48 ZIP | SHA256 `78945cf383a3d6c50c8128c74ee3f85124b2804e4241352d12ec52b4b5390e98` |
| Compatible native rank4 source | SHA256 `54feb6fd8c3227ac9cd36fa03493ba147f219163fb17cfeea929e29670c942f3` |
| Public original rank4 source | SHA256 `0e4c2eb39e60c3e1082b68064469c1b9af8527616f6fbe7048ede7c7dc94fc56` |
| Native rank14 source | SHA256 `34ba5a1403d22a8f9861851c2ddfb77a6ed57cc33554249f38bb9bf7b6bc1176` |
| Evaluator fingerprint on audited rows | `96c2d637800937dd82cd91e18e55a60cabdafbd15f90fe66b9d556091dd82e68` |
| Development device class | A100-PCIE-40GB; official contract is H100-SXM5-80GB |

The public repositories are associated with leaderboard ranks; they are not
hash-verified copies of evaluated leaderboard ZIPs. All exact per-allocation
sources/runtime fingerprints/base hashes are in the JSONL. Same scientific
runtime compatibility does not imply equal allocation load or execution bits.
378's rank-4 recovery used another allocation with a different NumPy normalized
RECORD despite matching version/metadata; retain that caveat.

The stored `population_sha256` and 16 `fork_fingerprints` refer to an unused
protocol proposal set. They are not native optimizer-state forks. Native
`first_evaluation_sha256` covers its first evaluated batch, not all 1,024 screen
inputs or the selected 16 starts. This is especially relevant to future changes
in screen geometry or donor construction. Historical-reference reuse saves
compute but cannot retroactively supply missing common-state data.

## Incomplete and queued evidence stays separate

Latest locally recorded authority at inspection is STATUS's **21:06 CEST** update.
No cloud inspection was needed for this research audit. Later heartbeat results
must be reconciled before operational decisions.

| Experiment | Local evidence state | Frozen question and source |
|---|---|---|
| EXP095 | 381 native complete;381 control and382 pair lack completed local endpoints | Unchanged native versus control breadth; `b4115af752540889977c1ff0cfe0560990073a4fe153105acf9d92fbcbc45568` |
| EXP096 | Two single arms queued; no scored result treated as complete | `lr_final_frac=1.0` versus native0.1 on377/379; `c578d7546253ba2a1f066d701c2152e3ac969ae73d59d16687bc1784de52c777` |
| EXP097 | Three single arms queued; no scored result treated as complete | Current archive merit versus extrapolation on377/379/380; `f226d1654af0482adaa064d0198a90c995c4eb9b2365eb3d12e785ca40bd8eae` |

EXP096/097 retain historical references and add scored full-history snapshots.
EXP097 also omits forecast history collection. Their contrasts include these
implementation costs and any allocation drift. They do not produce additive
ingredient effects or license combining their winners without testing the
combined recipe.

## Retrospective: keep results, revise their scope

| Evidence | What survives the audit | What to stop repeating |
|---|---|---|
| EXP030B, raw gate rehashed by PhD review | Exact180° squeezer gauge, invariants pass;1/3 wins, mean+0.122163 harm | Re-presenting the same recentering as a new route to improvement |
| EXP031/032, historical journals | Tested penalty homotopy failed; tested low-rank correction scarcely changed directions | “Constraints fail” or “there is no useful low-dimensional structure” |
| EXP051 and actual Round1 result | Exact archive recipe improved its development gate; submitted score0.885837/rank31of43 in retained official evidence | Development calibration as a proxy for the frontier |
| EXP056–062 | Static/endpoint priors failed downstream gates | Rejecting all donor information now that a different whole recipe wins |
| EXP065/080 | Small mixed action set; two selected state/action replays | Five topologies as enough controller labels; reset as a universally beneficial rule |
| EXP075/076R | Frozen recipes rejected; exact repeats reversed signs | Repeat variation as proof that all algorithms are indistinguishable |
| EXP082 | Tested relay loses all three4h pairs | Promoting short curvature wins; claiming every curvature method is disproved |
| EXP083 | First-gradient divergence at identical inputs in retained traced comparisons | Explaining all divergence by different RNG seeds or timing alone |
| EXP085R/088–091 | Width/depth tradeoff and mixed local branching; one specific adaptive rule lost | Short homogeneous chains as an ablation of native16-chain donor search |

Only EXP030B and the thirteen public-reference arms were newly revalidated at
raw-row level in this review. Other entries explicitly rely on the current
catalog, source-pinned reports and historical journals; this is not a claim to
have rerun or independently revalidated every campaign since August.

## Budget and operational authority

`lab/round2.json` preserves candidate freeze **September9 18:00 CEST**, **40 science
GPUh** for five untouched four-hour pairs, **8 GPUh** transfer/repeat, **12 GPUh**
overhead/contingency and review-ready packaging **September12 noon**. The portal
deadline was last verified September4 as September13 13:59 CEST; recheck it for
operations. The old104h ceiling is explicitly superseded by the deadline budget.

The inspected usage ledger sums to152.055556 accounted/reserved GPUh. This
includes18h for running allocation reservations and25.416667h for queued ones;
it must not be described as152.055556h already consumed or subtracted from104h.
No available-hours estimate can be obtained by that subtraction.

During this task, the user's original task transferred the existing30-minute
heartbeat here. Its full prompt and `docs/operations/mlcloud.md` were read.
This supersedes the initial handoff's ownership restriction, not the scientific
gates. No duplicate automation was created. Research outputs are local; this
review launched no jobs, inspected no cloud resources, altered no queues,
changed no submission and redeemed no usage reset.

## Additional local checks

[Corpus grouping](corpus-groups.json) was independently reproduced by importing
`audit_corpus_groups.py` with canonical `.venv/bin/python` and passing the exact
dataset path stored in that JSON. It imports h5py, not the evaluator. The script
also runs directly with that path as its sole argument.

`python3 docs/research/2026-09-07-six-perspectives/audit_systems_metrics.py`
reproduces [timing brackets](systems-metrics.json) from the five audited native
traces. These are descriptive intervals, not an identified overhead profile.
All three audits were rerun at completion and their outputs matched exactly.
Local Markdown links, Python syntax, JSON parsing, whitespace and file lengths
were checked; every new file stays below300 lines. No full `make audit` was run:
this change adds research notes and read-only audit scripts, with no harness
or optimizer behavior change.
