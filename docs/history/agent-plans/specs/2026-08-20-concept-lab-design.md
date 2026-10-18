# Learn2Design Concept Lab Design

## Goal

Build an intuition-first but mathematically exact learning artifact that explains
what Learn2Design optimizes, why the physical constraints matter, what Adam and
the archive/reset policy do, and how paired hidden-topology evidence supports the
submitted method. A reader should finish able to reconstruct the complete argument
without relying on the visual artifact.

The first release is a complete core loop, not a full course or a research
dashboard. It uses one continuous conceptual state from physical instrument to
competition score and gives the two-dimensional feasibility/reset laboratory the
deepest interaction.

## Audience and teaching contract

The primary learner is the repository owner. Secondary outputs should remain
suitable as supplemental research material for technically literate readers.
Every chapter follows this sequence:

1. introduce one new object in plain language;
2. let the learner manipulate or inspect it;
3. ask for a prediction;
4. reveal the consequence;
5. derive the corresponding equation;
6. connect it to measured evidence;
7. end with a concise reconstruction prompt.

Visual polish is subordinate to conceptual transfer. Every panel must answer a
named question. Decorative three-dimensional surfaces, dashboards without prior
conceptual grounding, and unexplained metrics are excluded.

## Teaching sequence

### 0. Physical and meta-learning purpose

Start before optimization. Explain how a gravitational wave changes optical path
lengths and therefore interference at a detector. The physical task is to tune an
interferometer for lower strain sensitivity over 20--5000 Hz while keeping optical
powers within experimental thresholds.

Then distinguish the meta-level task: participants submit an algorithm rather than
one detector design. The algorithm receives unseen topology graphs and must find
strong feasible continuous settings within four hours. The broader scientific
question is whether an AI system can learn a general instrument-design strategy
that discovers physically meaningful designs beyond human intuition.

### 1. Topology and continuous design

Show a topology as the fixed discrete arrangement of lasers, squeezers, beam
splitters, paths, and one detector. Show the aligned continuous parameter vector
as the tunable properties of that graph. Make clear that topology, not optimizer
seed, is the outer generalization unit.

### 2. Physical bounds and optimizer coordinates

Introduce bounded physical parameters `theta` and unbounded Adam coordinates `z`:

`theta = lower + (upper - lower) * sigmoid(z)`.

An interactive one-dimensional mapping must demonstrate that large changes in `z`
produce compressed physical movement near bounds. The explanation must separate
box-bound validity from the later physical power-feasibility test.

### 3. Simulator output, loss, and feasibility

Refactor the existing sensitivity-loss explorer into the shared chapter system.
Show candidate and Voyager-reference sensitivity curves, per-frequency log-ratio
contributions, optical power ratios, the numerical penalty, and the independent
physical feasibility flag.

The learner must see that a numerically attractive infeasible point cannot be the
scored incumbent and that changing the penalty does not change the physical
feasibility definition.

### 4. Two-dimensional window into the search

Use a declared analytic teaching surface in a normalized two-dimensional plane.
Display loss contours, box bounds, a physical-feasibility mask, gradient, effective
Adam update, current point, transient proposals, and best feasible archive. Explain
that the real search has roughly 200 coordinates and the plane is a local teaching
projection, not a reconstruction of a UIFO loss landscape.

The lab must allow useful trajectories to pass through infeasible regions while
the separate feasible archive remains protected.

### 5. Adam as point plus memory

Treat the optimizer state as part of the search state. Visualize first moment,
second moment, and bias-correction counter sufficiently to explain why the same
parameter vector can produce different next steps after a reset. Relate the raw
gradient, clipped gradient, and effective update without implying that the base
learning rate equals physical step length.

### 6. The reset fork

Fork one shared state into exactly three actions:

1. continue the current parameters and complete Adam state;
2. retain current parameters but reinitialize Adam state;
3. copy the best feasible archive parameters and reinitialize Adam state.

Ask the learner to predict each next trajectory before revealing it. Preserve the
archive in all arms. Distinguish these actions from a random restart or orthogonal
parameter kick.

### 7. Evidence and generalization

Transition explicitly from schematic teaching mode to measured evidence. Use the
common-prefix reset forks, exact submission-versus-Adam pairs, and topology-level
deltas to explain causal contrasts, promotion gates, and why one selected topology
does not estimate the ten-topology mean. Include evidence qualifications rather
than collapsing heterogeneous clocks or reused seeds into a single ranking.

### 8. Reconstruction check

End with prompts that require the learner to explain the physical aim, meta-learning
task, bounded mapping, loss/feasibility separation, archive invariant, three reset
actions, and evidence supporting submission 48.

## Repository architecture

`concept_lab/` contains small Python modules for schemas, evidence extraction, the
analytic teaching model, and static figure generation. `docs/explainer/concept-lab/` contains
the browser artifact as a small HTML shell, shared stylesheet, state module, and
one JavaScript module per chapter. New source files follow the repository's
300-line soft limit.

The existing `docs/sensitivity_loss_explorer.html` becomes a compatibility entry
that links to the new loss chapter; its duplicated 543-line implementation is
removed only after the replacement passes browser verification.

Generated artifacts are:

- `docs/explainer/concept-lab/data/evidence.json`, the compact browser evidence bundle;
- `technical_report/figures/concept-*.svg`, `.pdf`, and `.png`, the supplemental
  static figures;
- `docs/explainer/concept-lab/README.md`, the narrative and regeneration guide.

No framework, backend, database, deployment service, GPU run, or new simulator
evaluation is required.

## Evidence and provenance contract

Official documentation and authoritative persisted experiment JSON remain the
sources of truth. A deterministic builder validates input identity before emitting
the compact bundle. Each dataset or panel declares one evidence class:

- `schematic`: analytic teaching construction; supports no empirical claim;
- `measured`: values directly present in validated stored evidence;
- `inferred`: a derived summary with its source rows and limitations recorded.

The browser must display this class wherever interpretation could be ambiguous.
It must never interpolate a measured loss surface from sparse trajectories. A
future measured 2D probe can plug into the schema, but its absence is represented
as unavailable rather than silently replaced by the schematic plane.

The bundle records source paths, experiment IDs, topology seeds, clocks, method
labels, fingerprints when present, and qualifications. It excludes private secrets,
large raw archives, W&B credentials, and unsupported four-hour extrapolations.

## State and interaction model

One learner state persists across chapters: selected topology example, bounded and
unbounded coordinates, current feasibility, current point, feasible archive,
gradient, Adam state summary, scored-clock fraction, and selected reset action.
Chapter modules receive this state through explicit functions and do not reach into
one another's DOM.

Every initial render is useful without interaction. Controls use native accessible
elements, have visible labels and units, work by keyboard, and remain usable at
mobile widths. Motion illustrates a state transition only, honors reduced-motion
preferences, and never loops decoratively.

## Error handling

The evidence builder fails closed on missing, malformed, identity-mismatched, or
contradictory input rows. It never emits a partially validated measured bundle.
The browser displays an explicit unavailable-evidence state when measured content
is absent or schema-incompatible; it does not substitute mock numbers.

Schematic chapters remain independently usable if measured evidence is unavailable.
Static figure generation must identify the exact missing input instead of silently
skipping a panel.

## Verification

Focused tests cover:

- sigmoid bounds mapping and saturation behavior;
- sensitivity-loss decomposition, penalty, and independent feasibility semantics;
- feasible-archive retention through infeasible transit;
- the three reset actions and their state invariants;
- evidence schema, source identity, exact published metrics, and qualification
  preservation;
- deterministic evidence and static-figure generation;
- file-size and source-line budgets.

Browser verification covers the full chapter sequence, prediction/reveal behavior,
keyboard operation, responsive layouts at narrow and desktop widths, reduced
motion, missing-evidence rendering, and compatibility navigation from the former
sensitivity explorer. Static exports are visually inspected for legible labels and
correct evidence-class markings.

## Completion criteria

- The complete core loop is usable locally without GPU access.
- The learner can distinguish physical bounds, physical feasibility, numeric
  penalty, current point, archive, and Adam state.
- The reset lab implements exactly the three documented actions.
- Every empirical statement resolves to validated stored evidence.
- Every schematic surface is visibly labeled as schematic.
- The explanatory Markdown, interactive lab, and static supplement agree on the
  equations and reported results.
- Existing authoritative experiment files and submission 48 are unchanged.
