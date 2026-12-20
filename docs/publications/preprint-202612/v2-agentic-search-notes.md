# Learn2Design v2: how we narrowed the search

Revision note, 16 December 2026. Leave the submitted v1 unchanged. V1 explains how the final designs were produced and links to the experiment catalogue, but does not explain how the exploration shaped the choice of experiments.

## What to add

A short section, **How we narrowed the search**, before the post-challenge results. Explain how we used coding agents to propose and implement candidates, how `lab` compared runs with controls and recorded the lineage, and how Sebastian decided what to keep, discard, or confirm. Pick one trace from hypothesis to decision. Link to the corresponding code version, run records, and control so readers can follow it. Put extra examples in the appendix or catalogue.

## Two results worth carrying over from the talk

- **A five-minute lead was a poor reason to keep a method.** In HX6 block 1, 21 of 30 agent-generated screens beat the Leonardo baseline beyond the measured rerun noise at 300 seconds; none did at 1,200 seconds. Explain what this changed: keep the five-minute read as a cheap filter, use the twenty-minute comparison and rerun noise to judge persistence, and confirm claims about four-hour performance at the full budget. This is one screening block, not a four-hour result. Don't infer a new optical basin from the loss curve alone.
- **The agent narrowed onto one familiar method family.** In HX1, the long-context agent spent 12 of 20 rounds in one family and covered 4 of the 14 families shown in the talk. From round 5 onward it refined its own earlier schedule. A steered arm covered 12 families, but broader coverage did not demonstrate a better search mechanism. Report this as a descriptive pilot. A repeat explored six families; don't generalize the first run's count to all agents or carry forward the superseded 30-minute comparison.

Keep the agent experiments separate from the detector benchmarks: the agents helped explore and rule out directions; the paper does not establish that they independently discovered the final method, that the final solver needs an LLM at runtime, or that more agent exploration caused the headline gains.

## Sources to reopen

- [Workshop slides and speaker notes](../../talk-20261211/workshop-presentation/slides.py), especially the agent-search and `lab` slides.
- [HX6 protocol](../../research/2026-11-30-hx6-protocol.md) and [research approach](../../agents/research-approach.md) for the 300/1,200-second readout and screen decisions.
- [HX1 result](../../research/2026-11-26-hx1-result.md) and [corrected matched-horizon follow-up](../../research/2026-11-27-hx1-followup-result.md).
