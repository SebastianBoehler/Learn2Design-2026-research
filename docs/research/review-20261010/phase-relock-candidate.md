# L — bounded phase alignment before audition

October 10, 2026. **Implemented locally; static validation passed; runtime
qualification and scientific performance remain unverified.** This implements
the human's later request for new methods. The earlier numerical review's
post-audition proposal remains historical; this placement supersedes it.

## Mechanism and exact source

L starts from exact MAL4-old source `5377ee6f…` and C4 library `23dc8097…`.
It selects four library donors by stored source loss, with source index breaking
ties. It skips donors from the target topology. Selection uses no target outcome.
The existing key-based transplant supplies each target's candidate coordinates.

Only public `tuning` roles may change. L first scores ±0.25-degree probes
around each donor's current tuning. It selects at most two coordinates whose
finite, feasible probe improves the donor's baseline. It then tests 17-point
grids within ±2 degrees, excluding the repeated center and duplicate projections.
The second coordinate uses the repaired first-coordinate state. Bounds clip
proposals; no periodicity or wrapping is assumed. Every other logit stays exact.

Only a timely, feasible improved donor copy enters the audition pool. Original
native, near, corpus and library starts remain available. At most four copies
are added. Original MAL4 audition rungs and its 1,800-second timer are preserved.
The added work occurs before that timer starts, but after Objective logging.
It therefore advances the native four-hour clock and displaces main refinement.

The [helper](../../../lab/day_review_20261010/candidates/relock.py) uses public
`Objective.vmap_value_aux` in batches of eight. Padding is explicit in its trace.
There is no raw callable, simulator import, custom early evaluation or derivative
substitution. Compilation on the new value-call shape remains charged.

The phase search admits completed probes only within 300 scored seconds. Before
each new call, it reserves the largest observed batch duration. An unexpectedly
slow in-flight call can exceed that allowance; its actual overrun is recorded,
and late probes cannot supply repaired starts. Runtime is not predicted from tests.

## Hypothesis, alternatives and falsifier

**Proposed explanation:** a transplanted structure can be useful while its phase
alignment is wrong. Limited phase-only repair can retain that structure long
enough for ordinary audition and refinement to exploit it.

The strongest alternatives are coupled phase/structure mismatch, inadequate
local grid width, and mere benefit from purchasing extra local work. The fixed
four deepest donors can also miss the useful source design. C/R/CR use different
interventions; their comparison does not alone isolate relock's component value.
An equal-time ordinary-Adam repair is the later attribution control.

Qualification must retain nonzero direction/grid calls, correct public parameter
IDs, unchanged non-tuning coordinates, and working clock, feasibility and
admission guards. An accepted copy is not required on the engineering topology;
the analytic tests exercise positive admission. Zero accepted copies must be
reported as no measured useful repair. This remains a mechanics qualification,
without a performance verdict. The parent owns the protocol and admission.
The pre-audition placement avoids waiting for MAL4's ~1,700-second audition.
Current shared driver qualification uses a 2,100-second Objective budget;
that horizon is a mechanics diagnostic, not four-hour performance evidence.
Relock itself does not use the main learning-rate horizon.

A complete fresh-panel mean L-minus-MAL4-old that is nonnegative rejects this
implemented repair on that panel. It does not reject phase alignment in general.
A lower audition merit without better four-hour loss rejects the claim that
this merit change repays its charged cost. Keep seed repeats separate from new
topology coverage and preserve every failed attempt.

## Retention and local verification

`algorithm.relock_trace` is JSON-safe. It retains source donor identity, complete
initial/repaired logits, public parameter IDs, every padded and unpadded sample,
measured losses/penalties/feasibility, synchronized call times, admission decisions,
actual cost and overruns. The hook records each repaired copy's audition-pool index.
The shared worker retains this trace; it does not reconstruct missing final solver
ancestry. All feasible public calls count in the Objective's global incumbent.

The [builder](../../../lab/day_review_20261010/candidates/build_relock.py) verifies
all original package member hashes and refuses a different base source/library.
[Seven analytic tests](../../../lab/tests/test_day_review_relock.py) pass. They
check role preservation, measured improvement, padding/cardinality, feasible and
finite admission, clipping, clock cutoff/overrun, donor selection and exact hooks.
They instantiate no real Objective. The current official static validator passes
with zero warnings; SHA `fdc0ae8d4c341b6c493cd1559638246585517f38e171a5c9778fd23f926342e5`.

[Package manifest](../../../run_data/day-review-20261010/novel/L/manifest.json)
binds every member. ZIP SHA:
`0ab459c168439508789a2598e79c2920f9a69c2e3928e5eb36d0c05f4b4c283d`.
Generated optimizer SHA:
`aa248ef7c19f56cb89627dd74698c38a4cc9895466bcc00f63ff951790c80ca2`.
Requirements, dataset, canonical index and old library are unchanged.
No local real Objective evaluation, cloud operation or submission upload occurred.
