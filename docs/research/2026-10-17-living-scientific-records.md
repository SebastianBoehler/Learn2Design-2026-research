# Citation lead: living scientific records and agentic reproducibility

Recorded 17 October 2026 at the user's request.

## Reference and access

Fiona Y. Wang, Jaime A. Berkovich, Lee Marom, and Markus J. Buehler.
**Toward living scientific records through decentralized multi-agent systems
for materials discovery.** *MRS Bulletin*, published 15 October 2026.
[Publisher article](https://link.springer.com/article/10.1557/s43577-026-01180-1).
DOI: `10.1557/s43577-026-01180-1`.
BibTeX key: `wang2026living` in
[references.bib](../../technical_report/references.bib).

Verified against the publisher's visible abstract, code-availability statement,
and citation information, with metadata checked through
[Crossref](https://api.crossref.org/works/10.1557/s43577-026-01180-1).
The full article requires subscription access and was not read. The connection
below is our interpretation of those accessible sections, not a full-text review.

## Why it matters here

The abstract proposes a durable research record connecting evidence, assumptions,
failed attempts, critiques, and unresolved questions. Humans and agents can reuse
that record as research continues. Its ScienceClaw × Infinite example uses a
bounded computational resonance study with 15 documented resonators; this does
not establish a general guarantee of autonomous discovery or reproducibility.

The code-availability statement describes a public case-study deposit containing
corpus definitions, feature vectors, analysis outputs, generated geometries,
simulation inputs and outputs, artifact-ledger records, and SHA-256 manifests.
The publisher links the
[resonance-data release](https://github.com/lamm-mit/scienceclaw/releases/tag/resonance-data).
That deposit was not independently audited for this note.

This is a strong conceptual citation for our agent-readable research artifacts:

| Research-record function | Existing Learn2Design evidence surface |
|---|---|
| Questions, claims, assumptions, and decisions | [Research guide](../agents/research-approach.md) and historical [logic layer](../../research_artifact/logic/claims.md) |
| Branches, failures, and negative outcomes | Historical [exploration tree](../../research_artifact/trace/exploration_tree.yaml) and [catalog](../../research_artifact/catalog/README.md) |
| Exact executed implementations and file identity | Historical [source manifest](../../research_artifact/src/source_manifest.json) and campaign source fingerprints |
| Raw evidence distinguished from derived summaries | [Evidence contract](../../research_artifact/evidence/README.md) and raw archive manifest |
| Continued research and bounded reproduction claims | [Current campaign overlay](../../research_artifact/catalog/current_campaigns.json), linked receipts, and per-campaign reproduction scope |
| Exact submitted artifact identity | [Current submission manifest](../../submissions/current/manifest.json) |

The meaningful connection is preservation of the research process: another agent
can inspect what was tried, follow a claim to its evidence and source, understand
a rejection, and continue from unresolved questions. Sharing only final optimizer
code would preserve less of this context.

## Suggested use in the paper

Use this reference in the research-artifact or reproducibility discussion,
alongside the existing `liu2026agentnative` reference. Suggested wording:

> We organize the research record for continued inspection by humans and agents,
> linking claims and decisions to retained source, raw evidence, and unsuccessful
> experiments. This approach aligns with the living scientific records proposed
> by Wang et al. (2026).

The citation supports the record design, not our optimizer's scientific results.
Our implementation is not established as equivalent to their decentralized
multi-agent platform.

## Availability and reproduction boundary

The checked files demonstrate this record structure locally. They do not prove
that **all** current research artifacts are publicly available or independently
reproducible. The historical artifact has a dated snapshot cutoff, while current
campaigns use separate records. Some evidence lives in ignored local directories,
and individual campaigns explicitly record incomplete retention or replay limits.

Before claiming a complete public release, check a clean clone or release bundle:
resolve every cited source and raw-evidence pointer, verify file hashes, list
dependencies and execution commands, and state which results were independently
reproduced. Keep missing artifacts and hardware/runtime limits explicit.
