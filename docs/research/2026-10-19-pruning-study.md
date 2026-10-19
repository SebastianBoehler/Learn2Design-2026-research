# Does pruning make deep UIFO designs deeper? (2026-10-19)

Question: GraviTune's deepest broadband designs are pruned ("simplified") graphs that score -1.135 on the
competition objective, against -0.407 for their best full-template design and -0.828 for ours
([GraviTune re-score](2026-10-19-gravitune-rescore.md)). Would pruning deepen our designs, and why?
Code: `.journal/day-review-20261011/fused2/` (`prune.py`, `prune_verify.py`, `prune_gt.py`,
`prune_vacuum_rescore.py`, `prune_measure.py`, `prune_runner.py`, `vacfix.py`); raw outputs in the shared
notes folder `.../side-session-notes/local_fdf8bbc9-.../pruning/`. CPU only, float64, no cluster.

## Bottom line

1. **GraviTune's pruned depth is a simulator artefact, not physics.** differometor 0.0.5 adds vacuum noise
   at unused mirror and beamsplitter ports but not at unused circulator (`directional_beamsplitter`)
   ports. Pruning a circulator's neighbour leaves an open port that lets light out and no vacuum in. With
   vacuum added there (`vacfix.py`), the deepest simplified designs score __VAC_SUMMARY__. All are worse
   than the reference (loss > 0). The competition template never has open circulator ports, so competition
   scores (ours, the corpus, GraviTune full-grid) are unaffected.
2. **Exact in-template pruning exists, and it reproduces the physical pruned graph.** A deleted
   mirror/beamsplitter equals the template component with loss 1, reflectivity 0 and its power
   constraint dropped (`dump`). Embedding GraviTune children into their parent templates this way gives
   the vacuum-correct direct value to 1e-9 (idx 3: 0.66364; idx 6: 0.71068).
3. **For our designs:** __OURS_SUMMARY__

## Definitions (prune.Pruned)

| op | in-template | physical meaning | exact against |
|---|---|---|---|
| `dump` | R=0, loss=1, its power constraint dropped | component and its spaces deleted; neighbours see open ports with vacuum | explicit deletion, \|d\| <= 3e-9 (single and multiple, several designs) |
| `merge` | R=0, loss=0 (identity two-port), constraint dropped | mirror removed, its two spaces joined | explicit joined space, \|d\| ~ 4e-8 **after a 90 deg tuning shift** of the far mirror |

The merge needs a phase compensation: differometor (Finesse convention) gives a transmitted field
-i·sqrt(T), and each space contributes a factor -1. A transparent mirror is therefore a joined space plus a
lambda/4 microscopic offset, which a neighbour's tuning absorbs (checked: m10 at +-90 deg reproduces the
merge of ml11). Where the far end is another transparent component the offset moves on to the next
tunable surface. The physics is the same, but a merge is exact only up to that reparametrisation.
Mechanism switches: `optics=False` keeps template optics (constraint lifting only);
`constraints=False` keeps the constraints (loss/optics removal only).

## GraviTune: what the pruning actually did

- Simplification (`closeness_with_skip`) only deletes nodes and their spaces. In 44 parent/child pairs
  with the parent downloaded there are no added and no orphaned edges. Children delete 24-41 mirrors,
  up to 4 beamsplitters and up to 3 circulators.
- The parents are poor full-template designs: stored and re-scored loss +0.15 to +0.50. The reported
  -0.8 to -1.0 children come from re-optimising the pruned graph.
- Bisection on idx 6 (child -0.983): deleting one dark mirror (ml31, carrier <= 1e-7 W) next to
  circulator center31 carries the whole gap. Terminating center31's open port with an absorber, a
  reflector or a lossless transparent mirror (vacuum through its far port) all give +0.711. Only the bare
  open port gives -0.983. Low-frequency quantum noise at the readout rises about 17x when the vacuum is
  added.
- In-template embedding of 14 children (`prune_gt.py`): __GT_TABLE__

## Our designs

__OURS_TABLE__

## Is pruning legitimate?

- **Dump (deletion):** physical as long as every open port injects vacuum. Light leaving through a
  deleted component's position goes to a beam dump, which carries no power limit. In differometor this
  holds for mirror and beamsplitter ports and fails for circulator ports. Results that depend on an open
  circulator port are unphysical.
- **Merge:** physical (a removed transparent optic). It lifts the 2 kW soft-side limit that a
  transmissive optic in a bright path must respect, which is a real engineering limit on a substrate the
  merge removes. A merged design is a different instrument, outside the competition template, so it
  cannot be submitted.
- The competition's per-component limits make every transparent template mirror a 2 kW bottleneck on its
  path. Pruning legitimately removes that bottleneck. Any depth gained that way belongs to a larger design
  space, not to better optimisation of the competition problem.

## Implications

- **Dataset:** do not mix GraviTune simplified graphs into a deep-design dataset scored with stock
  differometor. Re-score with `vacfix.py`, or drop graphs with open circulator ports. Pruned designs of
  our own should be stored with their prune sets and labelled outside the template.
- **Simulator:** report the open-circulator vacuum omission upstream (differometor `build.py`, `all_ports`
  covers only `mirror` and `beamsplitter`). Also add the fix to differometor-fast if it mirrors this
  logic.
- **Template:** __TEMPLATE_IMPLICATION__

## Caveats

- 14 GraviTune children embedded; 150 re-scored with vacuum. Our-design numbers are 4 topologies and a
  few hundred Adam steps (short horizon). They show direction, not the four-hour limit.
- `vacfix.py` patches build in memory (`sys.modules`; `import differometor.simulate` returns a function
  re-exported by the package, which silently defeated a first version of the patch).
