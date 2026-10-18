# The outer learning loop: a policy hypothesis across topologies

The inner loop is ordinary optimization. For one fixed optical topology, an
optimizer changes continuous settings, evaluates loss and feasibility, and keeps
the best feasible design it has seen. A reset decision sits *inside* that run: at
one shared checkpoint, should the optimizer continue, rescue a state, or return
to its feasible archive?

The outer loop asks a different question: can one rule make that decision on a
new topology? Think of each topology as a different landscape. A route that
escapes a valley on one landscape can be unnecessary or harmful on another. A
shared policy would not memorize a route; it would read a state feature at the
fork and choose an action before either future tail is known.

## Direction before action

EXP-065 records **descent alignment**, the negative of the raw
gradient/update cosine. A cosine is an angle comparison: positive means two
directions point broadly together, zero means they are perpendicular, and
negative means they oppose. Negating the raw cosine puts the diagnostic in the
descent-alignment convention used by the lab: it describes how the effective
update relates to current local descent. It is a direction signal, not a proof
that one action must win.

The cosine uses the last evaluated raw gradient and optimizer update that led
into the saved fork. It is **not** a new gradient evaluated at the saved,
post-update fork parameters; treating it as one would change the measurement's
timing and meaning.

For each of five development topologies (seeds 173--177), the same checkpoint
was paired into rescue and archive-reset tails. Each run used a frozen
360-second prefix followed by an independent 240-second tail. All five used the
single optimizer seed 65101. The reported value is

```text
delta = rescue best feasible loss − archive best feasible loss.
```

Lower loss is better, so a negative delta favors rescue; a positive delta favors
archive reset. The observed labels were two rescue-favoring pairs (174 and 176),
two archive-reset pairs (173 and 175), and one numerical tie (177). The zero
descent-alignment separator shown in the concept lab is **posthoc**: it summarizes
these known development labels and was not used to choose an action during them.

| Topology seed | Raw gradient/update cosine | Descent alignment | Rescue − archive delta | Development label |
|---:|---:|---:|---:|---|
| 173 | -0.3001337513397361 | 0.3001337513397361 | 0.0002679569479484556 | archive-reset |
| 174 | 0.171286299994539 | -0.171286299994539 | -3.286965618456499 | role-prior-rescue |
| 175 | -0.4269641835780172 | 0.4269641835780172 | 2.166647999309736 | archive-reset |
| 176 | 0.06907730677154746 | -0.06907730677154746 | -0.2584538476388496 | role-prior-rescue |
| 177 | -0.09318390895225617 | 0.09318390895225617 | 0 | tie |

## Frozen candidate rule

EXP-067 freezes one zero-evaluation rule in the historical raw sign convention:

```text
if c_raw is finite and c_raw > 0 and role-prior-rescue is available:
    choose role-prior-rescue
else:
    choose archive-reset
```

Archive reset is therefore the fallback for zero, negative, missing, non-finite,
or otherwise invalid raw cosine, and whenever rescue is not explicitly
available. This is a posthoc candidate to falsify, not a trained controller.

## What this does not establish

Five rows from one optimizer seed are not a trained controller, a validation
set, a test of optimizer-seed robustness, or a hidden-topology estimate. The tie
on topology 177 needs special care: the prefix contained 374 feasible
evaluations. Both tails retained that inherited prefix archive; the archive tail
produced 1 feasible evaluation out of 955, while rescue produced 0 out of 952.
Their equal reported best loss therefore does not show that the actions were
equally useful. A threshold that neatly separates the other labels may simply
be a pattern selected from this small development set.

The next falsifier is simple and prospective: freeze the feature definition,
sign convention, threshold, tie handling, and action mapping; then apply that
rule once to fresh topologies before running either tail. Compare it with
always-rescue and always-archive under the same paired fork. If it does not
improve the prespecified topology-level measure, the shared-policy hypothesis
fails rather than being tuned again on its own labels.
