# Literature → mechanisms → experiments (structure generation)

October 8, 2026. Focused review for closing the capability gap (handoff:
[structure generation](2026-10-08-handoff-structure-generation.md)). Sources were read
in Chrome (IU EBSCO discovery for journal records; arXiv for open versions) and checked
against our own simulator where possible. Each entry: mechanism → how it maps to our 3×3
UIFO grid → concrete experiment and status. Measurements made today are marked
**measured**; everything else is a hypothesis.

## 0. Our objective in physics terms

Score = mean over 50 log-spaced 20 Hz–5 kHz of log10(S/S_Voyager), feasible only if every
element stays below its limit (hard 3.5 MW reflected, soft 2 kW transmitted, detector
10 mW). Half the frequency points lie above ~300 Hz, where Voyager is shot-noise
limited, so the score rewards *broadband* high-frequency sensitivity. **Measured:** our
Voyager reference is identical to the one in the GW Detector Zoo's strain files.

## 1. AI-designed detectors

**Urania / GW Detector Zoo** — Krenn, Drori, Adhikari, *Digital discovery of
interferometric gravitational wave detectors*, arXiv:2312.04258 → Phys. Rev. X 15, 021012
(2025); designs at github.com/artificial-scientist-lab/GWDetectorZoo.
- Mechanism: the quasi-universal interferometer (UIFO) turns topology search into
  continuous optimisation; ~1000 parallel constrained-BFGS runs, Boltzmann pool
  selection, noise kicks, pruning of ineffective elements, cross-seeding between
  frequency targets; ~1.5M CPU-hours. Best broadband solution: dual side-pumped L-shaped
  transducer, 4.8 % corner beamsplitter, 3 km filter cavity, 10 dB squeezing,
  ponderomotive squeezing with light (10 g) mirrors and a weak optical spring.
- Grid mapping (**measured**): the zoo's PyKat UIFO3 is *the same template* as
  Differometor's (`B{col}_{row}` ↔ `center{row}{col}`, 1 m centre spaces, tied
  inter-cell lengths, identical beamsplitter port convention). `lab/structgen/zoo.py`
  converts any zoo file into our pair keys plus its own topology string.
- Experiment and result (**measured**): on our metric the best broadband zoo design
  scores only **−0.137** vs Voyager over 20–5000 Hz (its 4.2× gain sits below ~60 Hz;
  ≈0 above 200 Hz); our deep endpoints reach −0.43 and the rank-1 entry −0.54. The
  direct translation also scores +2.7…+34 in our simulator (detection chain/convention
  mismatch). **Closed:** zoo designs cannot close the high-frequency gap. Kept: the
  *mechanism* (light test masses + high power, §2).

**Neural surrogates for designing GW detectors** — arXiv:2511.19364 (same UIFO, same
3.5 MW / 2 kW / 10 mW limits).
- Mechanism: transformer surrogate over UIFO subgraphs (Fourier features), trained on
  1M random designs, five active-learning rounds (6.6M simulator calls); 200k Adam
  trajectories on the surrogate, verified in the simulator. 3×3: reaches in ~3.5 h what
  direct optimisation does not reach in 5 days; models generalise beyond their data.
- Mapping: consistent with the rank-1 entry being deep after 15 min with ~70× fewer
  evaluations — an amortised/learned initialiser is plausible. Our analogue without a
  topology-conditioned model: a library of our own deep endpoints transplanted by key
  (MAL, §5), which every new four-hour run enlarges.
- Experiment: MAL fresh-panel validation (scheduled). A conditional generator is out of
  reach before October 15 unless MAL shows the library generalises.

**Graph neural networks for interferometer simulations** — arXiv:2512.16051 (same
group): fast surrogates; same conclusion for us (no time to train one reliably).

**Differometor** (Klimesch, Krenn et al.; github.com/artificial-scientist-lab/Differometor
and Differometor-Benchmark): JAX Finesse-like simulator, the competition evaluator. The
benchmark repository gives baseline optimisers, not structural priors.

## 2. Quantum limits and detector structure

**Energetic quantum limit** — Miao, Adhikari, Ma, Pang, Chen, PRL 119, 050801 (2017)
(EBSCO/BASE record + arXiv:1608.00766).
- Mechanism: the quantum Cramér–Rao bound ties strain sensitivity to the spectrum of
  power (energy) fluctuations in the test-mass cavities; for coherent light it reduces
  to the Mizuno sensitivity-bandwidth limit (∝ stored power). It is beaten by
  increasing the power fluctuation (squeezing) or by using the *test mass as a resource*
  (ponderomotive amplification/optical spring with light masses).
- Grid mapping: the hard limit is *per element*, so stored energy can be spread over
  several long high-finesse cavities; mirror masses are free in [0.01, 200] kg.
- Evidence (**measured**, 329 retained four-hour endpoints, 12 topologies): deep
  endpoints (loss < 0) vs plateau (> 0.35): mirrors < 1 kg 12.9 vs 5.2, R > 0.999
  18.5 vs 10.7, total laser power 296 vs 170 W, elements > 1 MW 6 vs 4. Within each of
  8 topologies, more sub-0.1 kg mirrors ↔ deeper endpoint (Spearman −0.09…−0.72, mean
  −0.50); laser power mean −0.48. N's sigmoid makes 0.05 kg a logit of ≈ −8.5 from a
  ~150 kg start, so Adam rarely gets there.
- Experiment: light-mass mutants (§5, LM) — causal pre-test on plateau endpoints, then
  as audition candidates.

**Signal recycling / resonant sideband extraction** — Meers (1988); Mizuno et al.,
Phys. Lett. A 175, 273 (1993); Buonanno & Chen, PRD 64, 042006 (2001) (detuned SR,
optical spring).
- Mechanism: a signal-recycling mirror sets the detector bandwidth independently of the
  arm finesse; detuning creates an optical spring (resonant gain at chosen frequency).
- Grid mapping: any boundary/inter-cell mirror on the detector side of the central
  beamsplitter can act as SRM; its tuning sets detuning. Our deep designs keep 4 km arms
  at the power limit and gain at 200 Hz–5 kHz — the SR-broadened shot-noise regime.
- Experiment: none separate; tunings are already free. Template construction was judged
  lower value than mutants (no single topology-agnostic template exists on random grids).

**Filter cavities / frequency-dependent squeezing** — Kimble, Levin, Matsko, Thorne,
Vyatchanin, PRD 65, 022002 (2001).
- Mechanism: a detuned filter cavity rotates the squeeze angle with frequency, giving up
  to 10 dB both at low (radiation pressure) and high (shot noise) frequencies.
- Grid mapping: a squeezer port feeding a two-mirror cavity on the boundary toward the
  readout path. Earlier probes found squeezing never helps at a fixed angle and is often
  decoupled; ≤ 0.5 in log10 even if perfect.
- Experiment: lower priority than LM/MAL (smaller ceiling, routing rarely exists).

## 3. Search: multistart, selection, quality diversity

- **Successive halving / Hyperband** (Jamieson & Talwalkar, AISTATS 2016; Li et al.,
  JMLR 18, 2018): equal-budget bursts with geometric culling — already our SH/MA
  audition. Lesson from our panels: early merit predicts final basins only weakly, so
  keep candidates *diverse* and protect strong natives (MA's guarantee).
- **Basin hopping** (Wales & Doye, J. Phys. Chem. A 101, 5111, 1997) and Urania's noise
  kicks: N's donor kicks are this; restarts/portfolios were measured as a wash.
- **MAP-Elites / quality diversity** (Mouret & Clune, arXiv:1504.04909, 2015): keep the
  best design per behaviour cell. Natural descriptors here: (#light mirrors, #high-R
  mirrors, laser power) — exactly the features that separate deep from plateau
  endpoints. Experiment: audition admission stratified by these descriptors (after LM).
- **Amortised optimisation** (Amos, *Tutorial on amortized optimization*, Found. Trends
  ML 16, 2023): learn a map problem → solution to warm-start solvers. Our cheap version is
  key-wise transfer of solved designs (corpus, then MAL); a learned conditional model
  needs more deep training designs than we have.

## 4. Inverse design and graph-based discovery

- **Photonic inverse design** (Molesky et al., Nature Photonics 12, 659, 2018): adjoint
  gradients plus continuation (relax binary structure, then binarise) and multistart.
  Mapping: reflectivities/masses near bounds are our "binarised" structure; continuation
  = start from relaxed masses and push them to the bound (the LM move does this jump).
- **Melvin / PyTheus** (Krenn et al., PRL 116, 090405, 2016; Ruiz-Gonzalez et al.,
  Quantum 7, 1204, 2023): discrete graph search plus pruning of edges that do not
  contribute. Mapping: deactivating components (R→0 transparent, or R→1 closed) is a
  structural move; earlier mirror open/close flips (NLS) gave no gain, so pruning is low
  priority.

## 5. Experiments that follow (ranked)

| Id | Variant | Mechanism | Status |
|---|---|---|---|
| MAL | MA + deep-endpoint library in the charged audition | amortised transfer of our deepest designs (−0.43…) by key; excludes the target's own topology | **measured: fresh panels 1–3 (12 topologies) −0.197 vs exact 449 (MA −0.073), R3 −0.236**; v2 library on panel 4 running (x9) |
| LM | light-mass mutants of the best audition candidates | ponderomotive / energetic-limit mechanism; deep designs use many < 0.1 kg mirrors | **closed (x8):** lightening masses of plateau designs ends worse than the control; heavy masses break deep designs — light masses mark deep basins but do not lead into them |
| QD | descriptor-stratified admission | MAP-Elites over (#light, #high-R, power) | after LM |
| FC | filter-cavity squeezing routes | Kimble 2001 | deferred (ceiling ≤ 0.5, routing rare) |
| ZOO | Urania zoo templates | — | closed (−0.137 on our metric) |
