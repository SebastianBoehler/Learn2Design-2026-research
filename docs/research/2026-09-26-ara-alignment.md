# ARA principles and the current research record

Reviewed September 26, 2026, against Jiachen Liu et al., [*The Last
Human-Written Paper: Agent-Native Research Artifacts*](https://arxiv.org/abs/2604.24658)
(arXiv:2604.24658v3). The paper is already cited as R01 in the frozen
`research_artifact/logic/related_work.md`; this note evaluates the living
workflow, not whether to import ARA's schema or tooling.

## Assessment

| ARA principle | Current alignment | Evidence and remaining gap |
|---|---|---|
| **Structured scientific logic** | Strong in reasoning; partial in structure | `docs/agents/research-approach.md` states evidence horizons, comparison rules and decision criteria. Campaign preregistrations define hypotheses, falsifiers, controls and limits. Claims and decisions still live in prose across `STATUS.md`, preregistrations and result reviews rather than one consistently machine-resolvable claim-to-experiment index. |
| **Executable specification** | Strong for frozen campaigns; uneven across history | `lab/` holds reusable code and campaign implementations; preregistrations freeze methods, seeds, bases, clocks and gates. Preparation manifests, source hashes, runtime records and validation receipts make many runs traceable. Reproduction still depends on following campaign-specific instructions and locally retained data; not every historical branch has an exact source snapshot or a clean-clone replay path. |
| **Branching exploration, including failure** | Good preservation; partial navigation | `research_artifact/catalog/experiments.json` records typed experiment relationships; campaign closure notes and raw receipts preserve failures, pivots and negative outcomes. Current and historical paths are distributed across campaign folders and reports, so a reader often has to reconstruct the branch and distinguish a failed setup, mechanism, short screen and complete endpoint. |
| **Evidence grounded to claims** | Strong where retention is complete; explicitly bounded | Frozen JSON, manifests, SHA-256 receipts, source/base/fork identities, validators and the authority rules in `STATUS.md` anchor many claims. Current results point to raw retention and terminal accounting. Coverage is not universal: bulk arrays may remain ignored or remote, and some historical source snapshots are known incomplete. A derived report or hash proves identity/integrity, not scientific correctness or replayability by itself. |

Overall, Learn2Design is **principle-aligned but unevenly navigable**. Its
research process already preserves substantially more than a paper narrative:
live status, preregistered protocols, code, failure records, retained outputs
and explicit evidence limits. The largest gap is connective tissue: readers
must often traverse several files to recover which exact evidence supports a
claim, how an experiment branched, and what level of reproduction is possible.

## Targeted improvements

1. Keep `STATUS.md` as the live routing page and the research guide as the
   compact reasoning contract; do not turn either into a second campaign archive.
2. For each new campaign, make the closure record link each principal claim to
   its preregistered test, exact source/base/runtime identity, raw receipt,
   validator result and decision. Mark missing links and unavailable bytes
   explicitly.
3. Add typed branch links when a result motivates, falsifies, redirects or
   leaves a successor unrun. Preserve failed setup and mechanism outcomes as
   distinct nodes; never rewrite the historical result to fit today's status.
4. State the reproduction level plainly: reviewable record, raw-data reanalysis,
   source replay, or independent rerun. Do not imply the latter from a manifest
   or prose description alone.
5. Keep improving the links prospectively. Do not refactor frozen campaigns or
   silently backfill missing historical artifacts as if they had existed.

The first implementation is `research_artifact/catalog/current_campaigns.json`:
it records current campaign state, source fingerprint, protocol/report, local
receipts, reproduction limits and typed lineage. `make campaign-audit` checks
the links and any locally available receipts; `make current-graph` merges these
records with the historical catalog into a rendered Mermaid page and JSON graph.

These are workflow principles, not a requirement to adopt ARA's directory names,
serialization, skills or review machinery. ARA improves access and reuse; it
does not establish that an experiment is valid, that preserved dead ends are
universally irrelevant, or that this competition's measurements generalize.
