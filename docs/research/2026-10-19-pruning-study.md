# Does pruning make deep UIFO designs deeper? (2026-10-19)

**Correction (2026-12-11).** The loss-removal result covers four pruned designs after 300 Adam steps. Binding hard-side power limits in those designs do not establish an optimizer-independent floor. [Claim ledger G8–G9](../publications/preprint-202612/claim-ledger.md#post-deadline-tests)

Question: GraviTune's deepest broadband designs are pruned ("simplified") graphs that score -1.135 on the
competition objective, against -0.407 for their best full-template design and -0.828 for ours
([GraviTune re-score](2026-10-19-gravitune-rescore.md)). Would pruning deepen our designs, and why?
Code: `.journal/day-review-20261011/fused2/` (`prune.py`, `prune_verify.py`, `prune_gt.py`,
`prune_vacuum_rescore.py`, `prune_measure.py`, `prune_runner.py`, `vacfix.py`); raw outputs in
`.journal/day-review-20261011/fused2/prune/`. CPU only, float64, no cluster.

## Bottom line

1. **GraviTune's pruned depth is a simulator artefact, not physics.** differometor 0.0.5 adds vacuum noise
   at unused mirror and beamsplitter ports but not at unused circulator (`directional_beamsplitter`)
   ports. Pruning a circulator's neighbour leaves an open port that lets light out and no vacuum in. With
   vacuum added there (`vacfix.py`), the deepest simplified designs score -1.135 -> +0.610,
   -1.096 -> +0.547 and -1.045 -> +0.664, all worse than the reference. Across 144 reproduced
   simplified graphs, 120 change. The best vacuum-correct design is **-0.503** (top-10 median -0.427,
   median +0.77), and 9 beat GraviTune's full-grid best (-0.407). The surviving deep ones are barely
   pruned (68-69 of 73 edges); the heavily pruned graphs (15-26 edges) were the artefact. The
   competition template never has open circulator ports, so competition scores (ours, the corpus, GraviTune full-grid) are unaffected.
2. **Exact in-template pruning exists, and it reproduces the physical pruned graph.** A deleted
   mirror/beamsplitter equals the template component with loss 1, reflectivity 0 and its power
   constraint dropped (`dump`). Embedding GraviTune children into their parent templates this way gives
   the vacuum-correct direct value to 1e-9 (idx 3: 0.66364; idx 6: 0.71068).
3. **For our designs, legitimate pruning buys 0.006-0.015, and it comes from loss removal.** Merging
   the 11-15 components at the reflectivity floor deepens our four best designs from -0.815/-0.722/
   -0.717/-0.707 to -0.830/-0.729/-0.723/-0.719 after 300 Adam steps. The same steps on the unpruned
   template gain at most 7e-5. Constraint lifting alone gains nothing (0 at x and after re-optimisation).
   Loss removal alone reproduces the full gain to within 4e-4. Our depth is limited by the 3.5 MW
   hard-side limit on the cavity mirrors (all four designs sit at it), which pruning does not touch.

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
- In-template embedding of 14 children (`prune_gt.py`, raw `pruning/gt_embed.jsonl`):

| idx | child, stock | child, vacuum | in-template dump (lift / keep constraints) | template, deleted R=1 | parent |
|---|---|---|---|---|---|
| 3 | -1.045 | +0.664 | +0.664 / +0.664 | +1.264 (infeasible) | +0.236 |
| 6 | -0.983 | +0.711 | +0.711 / +0.711 | +0.711 | +0.152 |
| 8 | -0.976 | +0.733 | +0.733 / +0.733 | +0.985 (infeasible) | +0.152 |
| 14 | -0.894 | +0.697 | +0.697 / +0.697 | +14.9 (infeasible) | +0.329 |
| 27 | -0.835 | +0.884 | +0.884 / +0.884 | +12.6 (infeasible) | +0.385 |
| 36 | -0.809 | +0.997 | +0.997 / +0.997 | +1.728 (infeasible) | +0.416 |

  All 14 embedded children score +0.66 to +1.05 in-template. Dropping the dumps' constraints never
  changes the value: the deleted parts carry no light at these points. The in-template dump equals
  the vacuum-correct direct evaluation to 1e-9 in every row checked.

## Our designs

Four best topologies from `fused2/data/` (R3 + factory), merge set = components with R <= 1e-11.
300 Adam steps in sigmoid z (LR 0.01 -> 0.001, float64, CPU), best feasible value; raw
`prune/measure_ours.jsonl`, re-optimised pruned designs `prune/pruned_designs.jsonl`.

| topology | merged | template x / +Adam | pruned x / +Adam | constraints-only x / +Adam | loss-only x / +Adam |
|---|---|---|---|---|---|
| 650941223 | 15 | -0.8151 / -0.8151 | -0.8299 / **-0.8302** | -0.8151 / -0.8151 | -0.8299 / -0.8299 |
| 82486105 | 14 | -0.7220 / -0.7221 | -0.7298* / **-0.7288** | -0.7220 / -0.7221 | -0.7298* / -0.7288 |
| 239637960 | 11 | -0.7166 / -0.7166 | -0.7228 / **-0.7228** | -0.7166 / -0.7166 | -0.7228 / -0.7228 |
| 1736868069 | 13 | -0.7071 / -0.7071 | -0.7176* / **-0.7187** | -0.7071 / -0.7071 | -0.7176* / -0.7187 |

\* infeasible at x: without the 5 ppm losses, circulating power rises above a limit on a *kept*
component. A short re-optimisation restores feasibility, keeping most of the gain.

- **Gain per decade:** 0.006-0.015 decades = 1.4-3.5 % in mean log sensitivity. That is what removing
  about 15 x 5 ppm of loss in the beam paths is worth (each loss point also injects vacuum noise).
- **Constraints:** at the stored designs only 650941223 has floor components near the 2 kW soft limit
  (3 of them, up to 1991 W). The others' floor components carry at most 830 W. All four designs reach
  3.5 MW on the hard side of a cavity mirror, so that limit binds. Pruning does not touch it.
- **"Transparent" is not "unused":** on an older R3 design (topology 196619468, -0.305), merging every
  component with R <= 1e-6 *worsens* it to +0.013. center32 (R = 1.5e-9, 1.9 kW) is a functional weak
  coupling: setting only its R to 1e-12 in the plain template gives -0.020. Prune sets must use the
  reflectivity floor (`--tol 1e-11`, the runner default), not a 1e-6 threshold.
- **Horizon:** 300 steps from a converged design barely leave its basin (the template control moves
  7e-5). A long optimisation could still exploit lifted soft-side limits. `prune_runner.py` tests that.

## Is pruning legitimate?

- **Dump (deletion):** physical as long as every open port injects vacuum. Light leaving through a
  deleted component's position goes to a beam dump, which carries no power limit. In differometor this
  holds for mirror and beamsplitter ports and fails for circulator ports. Results that depend on an open
  circulator port are unphysical.
- **Merge:** physical (a removed transparent optic, and its 5 ppm loss with it). It lifts the 2 kW soft-side limit that a
  transmissive optic in a bright path must respect, which is a real engineering limit on a substrate the
  merge removes. A merged design is a different instrument, outside the competition template, so it
  cannot be submitted.
- The competition's per-component limits make every transparent template mirror a 2 kW bottleneck on its
  path. Pruning legitimately removes that bottleneck. Any depth gained that way belongs to a larger design
  space, not to better optimisation of the competition problem. So far that gain measures zero; the
  measured gain is the removed loss.

## Implications

- **Dataset:** do not mix GraviTune simplified graphs into a deep-design dataset scored with stock
  differometor. Re-score with `vacfix.py`, or drop graphs with open circulator ports. Pruned designs of
  our own should be stored with their prune sets and labelled outside the template.
- **Simulator:** report the open-circulator vacuum omission upstream (differometor `build.py`, `all_ports`
  covers only `mirror` and `beamsplitter`). Also add the fix to differometor-fast if it mirrors this
  logic.
- **Template:** the fixed 5 ppm loss on every node costs our deep designs about 0.01 decades. The
  template's structure (forced edges, transparent-node power limits) is not what holds them at
  -0.83. A deep-design dataset can stay in-template; pruned variants are a small, well-defined
  extension (`dump`/`merge` sets + `Pruned`), not a different regime.
- **Cluster (optional):** `prune_runner.py` (fused_runner result.json keys + `prune`,
  `template_check`, `competition_valid: false`; plain differometor, batched Adam, budget excludes
  compile). Smoke: 10 steps, 2 lineages, CPU 0.8 evals/s, compile 9 s. Example pairing with a
  same-budget unpruned control on the same design:

      PYTHONPATH=$F2 python $F2/prune_runner.py --topology-seed 650941223 \
          --designs $F2/data/designs_r3.jsonl --budget 14400 --x64 --out $RUNS/prune-650941223-0
      PYTHONPATH=$F2 python $F2/prune_runner.py --topology-seed 650941223 --prune none \
          --designs $F2/data/designs_r3.jsonl --budget 14400 --x64 --out $RUNS/prune-none-650941223-0

## Caveats

- 14 GraviTune children embedded (parents available for 44 of 150); 150 re-scored with vacuum (144
  reproduced). GraviTune children were optimised with the artefact present. Re-optimising them with
  vacuum could recover some depth; that was not tested.
- Our-design numbers: 4 topologies, 300 Adam steps from converged designs (short horizon). They do not
  bound what a four-hour pruned optimisation could reach.
- Merge exactness was shown up to the 90 deg reparametrisation on single mirrors ending on a tunable
  mirror (|d| ~ 4e-8); dumps are exact (|d| <= 3e-9, `test_prune.py`).
- `vacfix.py` patches build in memory (`sys.modules`; `import differometor.simulate` returns a function
  re-exported by the package, which silently defeated a first version of the patch).
