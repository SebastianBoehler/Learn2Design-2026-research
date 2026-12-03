# Alternate source coverage readout

December 3, 00:54 Berlin. Four archived branch-at-commit designs and four
atlas endpoints per case were selected by geometry before stock scoring. All
eight designs per case were distinct and independently stock-feasible. The
local CPU check made 27 stock calls, including three retained anchors, and
zero Adam updates in 97 seconds.

| Case | Retained | Commit best | Atlas best | Commit low overlap | Atlas low overlap |
|---|---:|---:|---:|---:|---:|
| c2 | −0.71853 | −0.61619 | −0.52939 | 4/4 | 4/4 |
| c8 | −0.71261 | −0.56075 | −0.56009 | 3/4 | 4/4 |
| c9 | −0.59293 | −0.43711 | −0.29856 | 3/4 | 3/4 |

Low overlap means less than 0.5 hard-power share overlap with the retained
final. Of 21 low-overlap rows, zero were within 0.10 loss of the retained
final. Geometry-only selection produced broad routing coverage and did
not produce a near-anchor design in this sample. Its best same-case gaps
were +0.10233, +0.15186 and +0.15583. The sample leaves prospective source
performance and refinement unmeasured. Keep the standing interpolation
readout as the matched refinement check around strong retained designs.

[Frozen slates and original provenance](slates.json) · [Stock scores](readout.json) ·
[Protocol](protocol.md)
