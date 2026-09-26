# Flight search: first full-budget results

Snapshot: September23,2026 at14:19Shanghai. Three source-bound four-hour results
on reused topology423; three live prefixes on424. Lower feasible loss is better.
[Compact scalar evidence](evidence/2026-09-23-flight-afternoon-curves.json),
52221bytes transferred; no parameter/gradient arrays downloaded.

## Topology423: completed

| Method | Four-hour loss | Delta versus native |
|---|---:|---:|
| Native historical control | 0.356683 | 0 |
| Fixed-proposal historical control | -0.206510 | -0.563193 |
| DE | 0.423113 | +0.066431 |
| COUPLING | 0.162523 | -0.194160 |
| JOINT | 0.106787 | -0.249896 |

All three science allocations completed0:0, with source-specific mechanism replay
passed. Curve/result/event hashes, best feasible endpoint, count and four-hour
clock were verified during scalar extraction. Full local raw-array replay and
accounting closure remain pending. Native/fixed controls match the exact base;
submission213 is not a matched control on423, so this does not establish an
improvement over the submitted method.

![Completed topology423 curves](figures/2026-09-23-flight-423.png)

JOINT is the best new policy here, reaching0.106787 after132.399minutes and
making no subsequent incumbent improvement. COUPLING remains at2.261125 after
one hour and1.375526 after two, then finishes0.162523; all18opening transitions
were recorded and replayed. DE finishes0.423113 after42birth/selection events.
Activation is not proof that any individual component caused its outcome.

COUPLING provides a particularly strong counterexample to eliminating this policy
on a one- or two-hour loss screen. Its late recovery supports further full-budget
testing; it does not yet establish cross-topology benefit. JOINT and COUPLING beat
native on this case, while fixed proposals remains substantially stronger.

## Topology424: live, not four-hour outcomes

| Method / job | Observed scored minutes | Best feasible loss |
|---|---:|---:|
| DE /2908052 | 20.13 | 0.418828 |
| COUPLING /2908055 | 19.66 | 0.586417 |
| JOINT /2908057 | 19.17 | 0.420364 |

![Provisional topology424 curves](figures/2026-09-23-flight-424-live.png)

Live traces use flushed scalar improvement events, with host-recording timestamps.
Native-screen best is first plotted at search-start because its intermediate
timestamps are not retained in the running screen artifact; JOINT retains those
timestamps. No line extends beyond its observed prefix. Controls are truncated
to the displayed time horizon; these values must not be mixed into a four-hour
mean with423. First424scored starts were13:59:23.629,13:59:51.124 and14:00:21.218
Shanghai, so their four-hour horizons end approximately17:59–18:00 today.

The existing18-arm schedule remains unchanged; no fourth lane was launched.
