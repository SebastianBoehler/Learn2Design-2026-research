# What the Lux figures actually measure

20 December 2026. **The 24-hour target for ordinary 4×4 layouts with a paid library is −1.13351.**
The lowest 24-hour mean on the page, −1.244831, uses a 3×3 grid with four readouts
and 36 inline single-mode squeezers. The grid alone does not determine the search space.

[Interactive curves](data/2026-12-20-lux-figures/lux.html) ·
[Numeric exports](data/2026-12-20-lux-figures/) ·
[Feyer's German article](https://www.feyer.ai/de/news/lux) ·
[Figure resource](https://www.feyer.ai/de/news/lux/runtime.js)

I checked the captions, accessible descriptions and data used to draw all 22
canvas elements on this article, including the opening sequence and closing
illustration. They are rendered in the browser. The exports preserve the plotted
numbers and distinguish measurements, estimates and teaching examples. They
are aggregate series, with no individual Lux optimizer traces or complete optical
parameter vectors. Missing early measurements remain missing.

## Which search should we compare?

| Experiment | Published endpoint | Evidence and scope |
|---|---:|---|
| [Round 4](https://www.feyer.ai/de/news/lux#benchmark) | −1.1620 ± 0.0072 SE | Four H100-hours each on ten named challenge layouts, one run each. [Four bars](data/2026-12-20-lux-figures/round4.csv) include the top three official entries. |
| [Grid size](https://www.feyer.ai/de/news/lux#cmp-room) | 2×2 −0.96322 estimated, 3×3 −1.0203, 4×4 −1.0423 | [508 measured points and 64 estimates](data/2026-12-20-lux-figures/grid.csv), 16 runs per size, at 24 h. |
| [Component types](https://www.feyer.ai/de/news/lux#cmp-features) | From −1.018809 to −1.244831 | [32 checkpoints](data/2026-12-20-lux-figures/components.csv), ten parent circuits, 24 h each. All grids are 3×3. |
| [Library construction](https://www.feyer.ai/de/news/lux#cmp-start) | −1.13351 ± 0.0066 SE with a library, −1.04130 ± 0.0125 without | [792 records](data/2026-12-20-lux-figures/library.csv). Fifteen paired 4×4 layouts. Each gets 24 H100-hours, including library construction. |
| [Coordinate learning](https://www.feyer.ai/de/news/lux#cmp-moves) | 0.039 mean loss reduction | Five unseen 2×2 layouts, one hour each. Both methods used the same 6,144 samples from 256 earlier layouts. Only the aggregate effect is reported. |
| [Restart policy](https://www.feyer.ai/de/news/lux#restart-title) | −0.0256 learned minus timer | [234 timestamps per series](data/2026-12-20-lux-figures/restart.csv). 37 paired four-hour runs, ten layouts. Mean of best-so-far losses across 32 paths. |
| [Simulator](https://www.feyer.ai/de/news/lux#evaluate-faster) | Peak 6,962 full evaluations/s | [Six Lux and two Differometor rates](data/2026-12-20-lux-figures/h100.csv). Median over 20 open 3×3 layouts on H100, excluding compilation. |

### Grid size and library

At 28 minutes the grid-size figure has 4×4 at −0.7623 and 3×3 at −0.7619.
At 24 hours the difference is −0.0220. The 2×2 curve ends its measurements
at −0.9312 at eight hours. The page adds the subsequent gains from a
[separate 15-run benchmark](data/2026-12-20-lux-figures/extension.csv).
The drawings are generated from fixed random seeds. The 5×5 field at the
start of the page carries no measured five-by-five search series.

The separate 4×4 library comparison has a different sample size and a different
control curve. Use the paired control within that experiment. The 24-hour
difference is −0.09221, about 1.24× in sensitivity on a log10 loss scale.
Using the difference of the two published standard errors would give an
invalid uncertainty for that paired difference.

| Elapsed H100-hours per layout | With library | Without | With minus without |
|---|---:|---:|---:|
| 2 | −0.92993 | −0.90210 | −0.02783 |
| 4 | −0.96982 | −0.94596 | −0.02386 |
| 8 | −1.03521 | −0.97786 | −0.05735 |
| 12 | −1.09007 | −1.00745 | −0.08262 |
| 24 | −1.13351 | −1.04130 | −0.09221 |

The [generation records](data/2026-12-20-lux-figures/generations.json) give
ten generations of additions, a worked example and 15 schedules of charged
hours. The first three generations added 68, 66 and 66 designs. Construction
consumed 2–11 hours per run, averaging 6.47. The diagrams of the bank and
search paths illustrate the algorithm. The key decision is whether the last
generation improved the best loss faster than ordinary search. Each generation
uses neighboring layouts differing by one or two components.

That suggests a direct next comparison on new 4×4 layouts. Pair the same target
and start stream with and without building neighbors. Debit every simulation
and every library-building second. Test whether the running improvement per
second justifies another generation. The [one-minute Metal study](2026-12-20-metal-pools.md)
reuses an existing library, so it answers a different cost question.

### Hardware changes versus search changes

| Readouts | Inline squeezers | 1 h | 4 h | 24 h |
|---:|---:|---:|---:|---:|
| 1 | 0 | −0.853546 | −0.922420 | −1.018809 |
| 4 | 4 | −0.908776 | −1.010765 | −1.114592 |
| 4 | 20 | −0.914320 | −1.075008 | −1.169505 |
| 4 | 36 | −0.989673 | −1.154773 | −1.244831 |

The 20-squeezer series is embedded but omitted from the three visible cards.
The first jump changes both readouts and squeezers. The [P01 maps](data/2026-12-20-lux-figures/p01.json)
show the original detector at 01 and added balanced homodyne readouts at 14,
30 and 43. The three extensions place squeezers on all four arms of one,
five or nine cells. The article does not provide enough information to recreate
the extended readout objective, noise model and limits unambiguously.

### What the animation about gradients shows

A parameter slice holds every other parameter fixed. In a coupled system the
best tuning of one mirror depends on the other mirrors. The separate-step
method scales each coordinate. A full transformation also rotates and stretches
directions, allowing several parameters to move together. Both minimize the
same scalar loss. VALLEY already updates a full local curvature estimate. Learning
directions from other layouts could improve the first steps before enough local
information has accumulated.

The screenshot depicts an artificial two-dimensional valley. It uses four
illustrative training surfaces, an average angle of 0.52 radians, scales 0.30
and 0.05, and 22 steps. The diagonal and joint animations also use different
learning rates (0.10 and 0.07). Their plotted difference cannot recover the
reported one-hour measurement. The caption supplies the 0.039 result.

The restart animation simulates individual paths. The actual four-hour means
are −0.0635 without restarts, −0.6896 for the five-second timer and −0.7151
for learned decisions. The paired 95% bootstrap interval for learned minus
timer is [−0.0378, −0.0143]. The page reports similar best-of-32 results for
the two restart methods. The Round 4 benchmark instead used 192 transferred
starts plus 64 random starts, restarting after 90 seconds of stagnation from
a perturbed top-64 candidate. Its offline cost is unspecified.

### Opening and closing visuals

The cavity filter, interferometer and squeezed sensor use simplified analytic
objectives. [Recomputed paths](data/2026-12-20-lux-figures/demos.csv) include
their accepted steps and the two coordinate examples. The six application
illustrations cover metrology, imaging, navigation, communications, computing
with light and quantum circuits. They supply no timed optimization results.
The opening field combines a sensor example with seeded synthetic surfaces.
Its highlighted route and the closing diagram show illustrative [settings](data/2026-12-20-lux-figures/illustration.json).
The 11 split ratios, 11 phases and three port settings do not specify a complete
detector. No timing or measured optimum follows from those graphics.

## Measuring DIFO on the Mac

The [reproduction command](../../lab/valley_next/metal_match/README.md) uses DIFO 0.3.1
Precise on an Apple M4 Max. Each row includes sensitivity loss, power penalty and
the full physical-parameter gradient at 50 frequencies. No optimizer runs inside
the timer. The optical solves use Metal, with CPU work included. Each batch size
gets one warmup, then three synchronized timing blocks. The score for a layout
is batch size divided by the median time per call. Each cell below uses the median
of twenty layout scores. [Raw blocks](data/2026-12-20-lux-figures/metal.csv) and
[quartiles](data/2026-12-20-lux-figures/throughput.csv) retain the variation.

| Designs per batch | DIFO M4 Max /s | Lux H100 /s | Lux / DIFO | Differometor H100 /s |
|---:|---:|---:|---:|---:|
| 1 | 164.4 | 561 | 3.41× | 3.97 |
| 16 | 579.9 | 2,319 | 4.00× | 10.76 |
| 64 | 706.3 | 2,763 | 3.91× | — |
| 256 | 598.4 | 4,597 | 7.68× | — |
| 1,024 | 525.2 | 6,835 | 13.01× | — |
| 2,048 | 521.5 | 6,962 | 13.35× | — |

The first ten local layouts are the released Round 4 panel and the next ten are
fresh seeded layouts. We used nested batches of uniformly sampled physical
parameters. Feyer gives no exact input list or test vectors. At 2,048 the first
ten had median 616.1/s and the second ten 480.6/s. Order, contention and topology
are confounded. The hardware, software, arithmetic and input populations can
all affect these numbers. Cooling was not measured. DIFO's best tested batch
was 64. Matching that batch, Lux ran 3.91 times faster. Peak to peak it was 9.86
times faster. A 151-row/s end-to-end search average includes host optimization,
compilation and forward-only screens. It cannot be used in this table.

## A physical test on the published P01 layout

Reconstructing the original single-readout P01 map gave topology
`CEGAAFFCA-DSSSLLSSSSLS` and 194 parameters. It did not match a Round 4
layout or any lib-v6 orbit. The [adaptive Metal search](2026-12-20-metal-pools.md)
ran for 60 seconds with seed 2026122091 and 10,582 admitted evaluations.
Its [stock result](data/2026-12-20-lux-figures/p01-check.json) was −0.63702216
with all original bounds and power checks satisfied. Feyer publishes an average
over ten parents. The individual P01 target is unknown.

### A measured interaction

I tested all 1,128 distinct pairs of 48 mirror tunings with the four possible
sign combinations at 0.00001°, 0.0001° and 0.001°. For the largest step, 1,364
of 4,512 combinations passed the power checks for both singles and the joint
move. Among these the strongest departure from additivity involved mt13 and
m03. This is a deliberately selected example. The [independent repeat](data/2026-12-20-lux-figures/coupling-check.json)
used stock dfbench 0.3.3, the same parameter vector and the four settings below.

| mt13 change | m03 change | Feasible loss |
|---:|---:|---:|
| 0° | 0° | −0.637022 |
| −0.001° | 0° | +0.290819 |
| 0° | +0.001° | +0.923300 |
| −0.001° | +0.001° | −0.635149 |

The additive prediction would be +1.85114. The simultaneous move preserved
almost all the original performance. It did not improve the starting point.
The [41 × 41 scan](data/2026-12-20-lux-figures/slice.csv) changes these two
settings in steps of 0.00005° with all others fixed. Metal found 1,192 feasible
points out of 1,681. The lowest feasible value was at the center. Tiny apparent
improvements below one millionth in the broader scan are comparable to numerical
differences between solvers. This shows why coupling matters for search direction,
without establishing that separate searches over small blocks improve the endpoint.

### Trying to leave the valley

After 128 shared evaluations on P01, each branch got 1,024 additional queries.
The [stock results](data/2026-12-20-lux-figures/moves-ref.json) were −0.64971
for the existing projected restart, −0.64947 continuing the parent, −0.64504
resetting the optimizer in place, −0.64004 for a curvature-scaled displacement
and −0.63963 for a temporary bias away from the bounds. All six points including
the starting design passed. These tests are separate from the one-minute result.

For the last two branches we used suggestions from an independent Fable review.
The displacement drew Gaussian coefficients in the SR1 eigenbasis, scaled by
√(2/(|λ|+0.4)). Eight charged trial amplitudes sought a penalized rise of 0.2.
The closest achieved 0.395. The other branch spent one evaluation measuring
gradients in fractions of the coordinate range, logarithmic for lengths and masses.
It penalized movement toward 36 near-bound coordinates. The field strength took
multiples 2, 0, 1, 0, 0.5, 0 of the median positive outward price in 128-call
blocks, followed by unbiased refinement. Only feasible unmodified losses counted.
Both experimental moves lagged continuation on this one design. The [search note](2026-12-20-metal-pools.md)
describes the wider set of mechanisms and controls.

### Growing P01 to 4×4 and transferring back

We extended the P01 design by one row below and one column to the left, filling
new cells with ordinary beamsplitters. The [earlier grid protocol](2026-12-20-grid-search.md)
keeps the original upper and right edges, maps six untied lengths into new
geometry and tests the four combinations of 0.12 m and 4,000 m for the two
adjacent spacings. The isolated development build supports this experimental
size. The release checkout was untouched.

All four [4×4 branches](data/2026-12-20-lux-figures/p01-4-ref50.json) had 512
evaluations each. The best reached −0.62833 with both spacings starting long.
We copied 188 parameters back and restored the original six lengths. After 512
further calls per trajectory, the best [returned 3×3](data/2026-12-20-lux-figures/p01-back-ref50.json)
scored −0.62265. A parallel 512-call reset directly on the original P01 point
scored −0.64174. All nine endpoints passed stock evaluation. The detour used
more compute and still lost. These four related extensions of one known circuit
cannot stand in for Lux's 15 independent target layouts.

## Methods and checks

The [extractor](data/2026-12-20-lux-figures/extract.py) reads numeric literals
without running third-party JavaScript. It pins the SHA-256 digest of the
[German animation resource](https://www.feyer.ai/de/news/lux/runtime.js).
The [demo calculator](data/2026-12-20-lux-figures/demo.py) recomputes teaching
paths separately. To regenerate the data, save that resource verbatim as
`feyer-runtime.js`, then run from the data directory with a new output directory.

```sh
python3 extract.py feyer-runtime.js regenerated
(cd regenerated && python3 ../demo.py)
```

The resource hash is `75cbb20e1beb67f8334227d578ea4783552843d1df38446df2f98c99307d2371`.
The original is retained locally under `run_data/metal-pools-20261220/`.
The inspection used the article and figure code on 20 December 2026.
The public aggregates do not identify the 20 simulator inputs, the 15 library
layouts, the full set of ten component parents or the 6,144 training designs.
The chart cursor reports the most recent stored point up to its time.
