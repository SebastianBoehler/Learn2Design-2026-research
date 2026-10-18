# Reading the interactive article

Serve this directory and open `index.html`. The article is a continuous reading
page; each figure supports the explanation around it.

- **One design attempt:** change a setting, simulate, check power limits, and
  retain an improving feasible candidate. The four stages share one instrument.
  At phone widths, the instrument and its outcome stack vertically.
- **One rule, many landscapes:** drag the 3D surface to turn and tilt it. Arrow
  keys also rotate; Home restores the camera. The contour map shows the same
  surface from above. The scripted search plays while visible, holds its ending
  for two seconds, and starts a new replay and archive. Pause and timeline
  scrubbing stop autoplay. Reduced-motion preference disables automatic play;
  readers may still start it explicitly.
- **Coordinate geometry:** compare equal internal-coordinate increments in the
  middle and near a bound. Values come from the same sigmoid helper as the
  later coordinate slider. This is map compression, not gradient clipping.
- **Feasible corridor:** compare a direct route toward low loss with one staying
  inside a hypothetical feasible corridor. This picture is an interpretation,
  not reconstructed detector geometry.
- **State operators (chapter 8):** a keep/replace matrix over point, Adam memory,
  archive and clock. Pick an intervention to see its state transition. No row
  touches the archive. Mirrors `technical_report/figures/tikz/fig-state-operators.tex`.
- **Submission object (chapter 2) and evidence ladder (chapter 11):** static SVGs
  in `figures/`, built from the TikZ sources with
  `technical_report/figures/tikz/build.sh`. Regenerate and copy them after editing
  the `.tex`; quoted numbers must stay in step with the technical report.
- **Official Round 3 (chapter 11):** rank 10/60 to 17/67 with a nearly flat mean,
  scoped as non-causal because topologies and entrants differ between rounds.

- **Meta-learning approaches:** compare learning an initialization, selecting a
  search method, and learning search decisions. Each explanation names the
  information consumed, the output, and what transfers to an unseen graph.
  Primary references are linked inside the article. These are possible routes,
  not claims that the submitted optimizer implements them.
- **Reset mechanisms:** compare continuation, clearing memory, returning to the
  best feasible design plus clearing memory, and a fresh position plus clearing
  memory. Each arm forks from the same 22-step Adam checkpoint on an analytic
  teaching surface. Scrub up to 45 further steps; each step recomputes the local
  gradient. White ring = shared checkpoint, colored dot = current position,
  diamond = selected arm's best feasible archive. Other arms remain faint for
  comparison. A fresh start uses a fixed illustrative draw for repeatability.
  Both topology choices support direct camera manipulation.

The multistart replay is scripted. The reset trajectories are computed Adam
steps on an analytic function. Neither visual is measured UIFO geometry. The
validated empirical evidence bundle is separate and unchanged.

Focused verification:

```sh
node --test lab/tests/landscape-geometry.test.mjs lab/tests/reset-landscape.test.mjs concept_lab/tests/*.test.mjs
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest concept_lab/tests -q -o addopts=''
```

The reset tests check state semantics, local-gradient updates, independent
feasible archives, full camera rotation and tilt, loop timing, visibility,
explicit pause, and reduced-motion behavior. Browser review covers the actual
controls and responsive layouts.

## Measured experiment chapter

The separate `#measured` chapter uses `measured-view.js`, `measured-plots.js` and
`concept_lab/measured_data.py`. It adds an actual reconstructed graph, measured
curves and sparse PCA snapshots from EXP091, and local EXP092 progress refresh.
The analytic teaching figures above retain their original evidence class.
See [MEASURED.md](MEASURED.md) for exact semantics and reproduction. Mobile
figures stack vertically and expose point values in text as well as SVG titles.
