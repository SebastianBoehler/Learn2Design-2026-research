# Fourth policy: let trial trajectories mature beside continuing parents

The user approved two more four-hour runs after the current three-lane schedule,
using two existing lanes to cover the remaining sleep window. The selected
deferred proposal comes from the independent ML review: MATURE, a population
policy with delayed offspring admission and lottery-protected continuation.

This addresses a different question from the three currently running methods:

| Policy | Main intervention |
|---|---|
| RELAX | Refine a proposed jump, then compare it with a saved parent state |
| EXCHANGE | Move better exploratory lineages into quieter refinement roles |
| SPG | Change optimization geometry to normalized coordinates |
| MATURE | Continue parents and children together before selecting a lineage |

Earlier fixed423 recovered from an early disadvantage and won substantially at
four hours; BASIN424 showed the opposite ranking reversal. This motivates
testing maturation and protected continuations, but does not prove the missing
counterfactual outcomes. QN's failure likewise does not establish an Adam ceiling.

MATURE preserves eight long-lived anchors. After one hour of local search it
keeps four refined incumbents and gives four new trials their own slots. Two
are logit mutations and two unused screened starts. Both parent and child are
judged only on subsequent evaluations. Two lottery-selected children survive
the whole remaining run; the other pairs are compared after at least a full
hour, followed by one final trial generation. There are no further admissions.
Parameters, moments and age always migrate as a matched evaluated state.

The full policy differs from native in several ways. These two development
comparisons evaluate its net result; they do not isolate delayed admission,
lottery protection or mutation geometry. A successful policy would motivate a
matched-proposal ablation and fresh topology panel, both separately authorized.

Preregistration: [MATURATION-SEARCH-004](../../lab/maturation_search/preregistration.md).
The source was frozen after362 focused policy, replay, integration and controller
tests. Independent mathematical review verified state migration and maturation
semantics; a start-clock replay defect was fixed before the final freeze.
The complete-arm validator also requires both birth and admission to activate.

Final source:9a5633c52a0ef0fe198fc87b47064b233c0aa8ebd39ac438039dbfbed40daead.
The first unlaunched freeze was rejected by the source-drift guard when final
edge-case tests changed, before remote actions. Its evidence is preserved;
there was no cancelled or repeated GPU attempt.

MATURE423 waits for exact RELAX424 job2906320; MATURE424 waits for exact
EXCHANGE423 job2906325. Each has a separate zero-evaluation smoke and four-hour
science allocation. Native and fixed423/424 controls are reused. Timing is
approximately04:30 to08:30-08:45 Shanghai September23, not a strict08:00 limit.
Exact acknowledged job identities live in`run_data/maturation-search/deployment.json`.
No heartbeat, submission change, automatic retry or additional experiments.

## First measured-search view

`run_data/architecture-search/search-view-20260922/index.html` is a standalone
offline HTML artifact. It includes a scored-time slider, topology selector,
sampled evaluated candidate clouds, complete post-screen record discoveries and
complete loss curves against native/fixed controls. Every displayed source file
is checked against its retained result hash; missing arrays are explicitly counted.

The map uses PCA of normalized sigmoid coordinates with equal method weights
per topology. It does not infer optical behavior, physical distance, basin
membership or unvisited losses. Connected record discoveries can switch chains
and are not individual optimizer paths. Full individual-lineage replay is a
separate richer view, not something this first artifact claims to implement.
No Objective evaluations were added. Data/cutoff checks and JavaScript syntax
pass; browser visual testing was blocked by local-file URL policy, so interactive
rendering is not claimed verified. The HTML and numerical manifest remain local.
