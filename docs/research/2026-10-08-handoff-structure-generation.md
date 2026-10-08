# Handoff: from borrowing donor basins to generating structures

October 8, 2026, ~09:30 Berlin. For a fresh thread. Final deadline: October 15 AoE
(= October 16, 13:59:59 Berlin; only the last upload before it is scored, on 10
private size-3 topologies). Current submission: **Codabench 449** (behavior-
equivalent regular-module rebuild of N366, `submissions/current/manifest.json`).
Uploading a replacement needs the user's explicit approval; the user uploads
manually (Claude-in-Chrome uploads cap at 10 MB, packages are ~95 MB).

Read in this order: this file → `STATUS.md` (top entries, October 7–8) →
[basin-start findings](2026-10-07-basin-starts.md) →
[geometry findings](2026-10-07-geometry-findings.md) → `docs/submission.md`.

## 1. Where we stand (A100, seed-matched vs fresh runs of the exact 449 module)

All numbers: 4-hour runs, loss difference arm − 449 on the same topology and
optimizer seed, averaged within topology, topologies weighted equally. Tool:
`.venv/bin/python -m lab.submission_clean.compare run_data/policies-20261007/raw --sync <roots>`.

| Policy (what it changes in N) | Round 3, 8 cases | Fresh topologies |
|---|---|---|
| PT: 8 native chains + 8 from a charged 96-donor audition | −0.075 (5/8 better) | — |
| PTC2: PT, audition adds best 64 of a 4096-design corpus screen | −0.151 (7/8) | **+0.012** (3/4 better, one large loss) |
| N-SH2: no native screen, SH over 96 near + 64 corpus | −0.147 (5/8, 1 seed) | — |
| MA: merit admission — natives join the audition, best 16 by burst merit, ≥4 natives kept | −0.250 (6 cases, 1 seed so far) | **pending (decision gate)** |

Lessons that hold:
- Basin selection in the first ~15–30 minutes decides the endpoint. Local
  refinement, curvature methods, power-wall geometry, one-move scans and restarts
  are closed (geometry findings §1–7).
- N initializes from only its 16 nearest donors; initial loss barely predicts which
  start ends best; topology distance does not predict donor transfer — corpus
  designs from unrelated topologies (Hamming 15–17 of 22) are often the best starts.
- Wherever plain N already finds a strong basin (Round 3 case 6, fresh topology
  1251622676), giving up native chains costs 0.13–0.45. MA reduces but does not
  remove this.
- Same-seed N reruns vary a lot (case 1: 0.090 vs 0.298): judge only panel means
  with exact fresh controls; the Round 3 gain of PTC2 (−0.15) vanished on fresh
  topologies (+0.01) — always confirm on fresh topologies.

## 2. The gap, decomposed (8-case Round 3 yardstick)

| Reference | 8-case mean |
|---|---:|
| Rank 1 (judewallis) | −0.541 |
| Rank 2 | −0.445 |
| Rank 3 | −0.292 |
| Rank 5 | −0.144 |
| Rank 10 | −0.100 |
| **Best single run per case, any of our variants (oracle, upper bound)** | **−0.163** |
| MA official seed (6 cases) | −0.037 |
| Official N / 449 | +0.168 |

- **Reliability gap** (MA → −0.16): the good basins exist in the donor/corpus space;
  policies find them only on some seeds. Closable with selection/admission work.
- **Capability gap** (−0.16 → top 3 at −0.29, winner −0.54): even our best run per
  case is 0.15–0.7 behind the winner on most cases (case 1: our best 0.090 vs
  −0.618; closest: case 2 −0.432 vs −0.544, case 6 −0.358 vs −0.514). The winner
  reaches basins no transplanted donor gets near → **generate structures**.
- Winner logs ~8 points per ~61 s, deep by 15 min (−0.08 vs our +0.50); rank 2 uses
  our exact call signature. Their methods are unknown.

## 3. Physics we know (for structure generation)

- Score = mean over 50 log-spaced 20 Hz–5 kHz of log10(S/S_Voyager); feasible only if
  every hard/soft/detector power ≤ limit (hard 3.5 MW).
- N's typical plateau is flat ≈ +0.45 per band; good designs are ≈ −0.5 to −0.6 from
  190 Hz up (a factor ~10 in amplitude): structure (how stored power becomes signal),
  not polish. Plateau designs hit 3.5 MW with ~100 W input; good case-6 design ~620 W.
- Squeezing never helps in our designs; when a squeezer couples (case 7) a fixed
  angle worsens the band mean at every angle → needs frequency-dependent squeezing
  (filter-cavity-like structure), not routing.
- Stiff directions (1e10–1e13) are reflectivities/tunings at resonance; resonances
  need linewidth-scale precision (~1e-3–1e-1 deg).
- Grid: 3×3 interior beamsplitters (types/orientations in the topology string) and 12
  boundary ports (laser L, squeezer S, detector D, homodyne H); parameters keyed by
  grid position and property (`optimization_pairs`), which is why designs transfer
  across topologies by key.

## 4. New direction: generate structures (hypotheses to research and test)

1. **Physics templates**: recognise in the target topology a laser → beamsplitter →
   two long arms → detector path; construct dual-recycled Fabry–Pérot Michelson-like
   settings (arm cavities at 4000 m, high-R end mirrors, power/signal recycling,
   resonant tunings) as starts; let N/MA refine them.
2. **Multi-donor recombination**: recombine corpus designs by grid region/component
   block (N already has `transplant_composite`; extend to crossover between the best
   auditioned donors) inside the charged audition.
3. **Learned generator**: amortized initialization from the 30k corpus (position-keyed
   parameters → conditional model on topology string) to propose starts.
4. **Structural QD search**: enumerate/evolve open/closed mirror masks and resonance
   assignments, screened by short bursts (successive halving) — the selection machinery
   from MA/SH carries over.
5. **Frequency-dependent squeezing** via filter-cavity structures (potential ≈ −0.5 in
   shot-noise bands, large on its own).

## 5. Literature task (Claude in Chrome; the user logs into the IU online library)

Search, read and summarise actionable mechanisms (not general overviews):
- AI-designed interferometric detectors: Krenn, Drori, Adhikari et al., "Digital
  discovery of interferometric gravitational wave detectors" (Urania; arXiv, December
  2023 — verify venue/version); Differometor (the simulator) and the Learn2Design
  challenge papers/repos (the corpus came from those campaigns).
- GW detector design: dual-recycled Fabry–Pérot Michelson, Voyager, signal recycling
  detuning, quantum noise (Buonanno–Chen, Kimble et al. 2001), filter cavities.
- Optimization: multistart/basin hopping, successive halving/Hyperband, quality-
  diversity (MAP-Elites), amortized/learned initialization, topology optimization in
  photonics (inverse design), graph-based experiment design (Melvin, PyTheus).
Deliverable: `docs/research/2026-10-08-literature.md` with per-source mechanism →
how it maps to our grid → concrete experiment.

## 6. Experimental protocol (keep)

- Arms are packages built by `lab/submission_clean/build.py` + `variants.py`
  (variants N, SH, SH2, PT, PTC, PTC2, MA; add new ones as anchored edits with tests;
  existing packages must stay byte-identical).
- Every comparison uses a fresh exact-449 control (`clean`, source f9838fc7b3ea) on the
  same topology and optimizer seed; 4-hour budget; charge every evaluation.
- Panels: Round 3 cases 1–7, 9 × seeds {official, +1000003}; fresh panel 1 topologies
  796244237, 1251622676, 1431800903, 2029672185 × optimizer 20261007/21261010;
  fresh panel 2 627469391, 97400153, 941857851, 515617822 × 20261008/21261011 (drawn
  from Random(20261008) without generation). 449 controls exist for panel 1 (x1) and
  are running for panel 2 (x3) — reuse them. Draw new fresh panels the same way.
- Replacement bar: fresh-panel mean clearly negative (≤ −0.02, robust to dropping a
  topology) plus a favourable Round 3 mean; then static validator + `--run-local`.
- Quick screens: 1-hour prefixes only for mechanics; never compress N's schedule
  (`PhaseObjective` compresses it — compare native-clock prefixes).

## 7. How to run (proven October 7–8)

- Build: `PYTHONPATH=. .venv/bin/python -m lab.submission_clean.build --n366 <extracted N366 dir> --out run_data/final-<v>-<date>/package --variant <V>`;
  validate: upstream `tools/validate_submission.py` (`git show origin/main:tools/validate_submission.py`).
  Extract N366 from `run_data/round3-preparation-20260929/campaign-galvani-independent/packages/N.zip`.
- Plan: `PYTHONPATH=. .venv/bin/python -m lab.r3_replay.plan --out <stage> --root <remote root> --assets run_data/r3diag-20261006/stage/assets --wave <w> --time-limit 04:45:00 --job pkg:<case0>:<pkg>[.s1]:14400 --job pkgx:-1:<pkg>@<topo>@<opt>:14400`
  (kinds also: basin, dscreen, cscan, geo, equiv). zsh: pass `${=J}`.
- Stage: fresh remote root per code change under `/mnt/lustre/work/gehler/gfh527/learn2design/`,
  mode 700; copy `repo/lab` (campaigns r3_replay reset_age nls geometry submission_clean basins),
  `assets/` from `r3diag-w8-20261007`, packages to `<root>/<pkg>/`; verify sha256
  local vs remote (`LC_ALL=C sort`); launch per task on the login node:
  `PYTHONPATH=<root>/repo setsid nohup <venv-python> -m lab.r3_replay.launch --spec tasks/<t>/control/spec.json --script tasks/<t>/control/job.sbatch --outcome tasks/<t>/control/outcome.json &`
  (venv `/mnt/lustre/work/gehler/gfh527/learn2design/exp123-gentle-refinement-20260916-235735-fecfe302/venv/bin/python`).
- Concurrency ≈ 36 A100s for us; a 4-hour run takes ~4h05; ~20–25 panel iterations
  remain. Monitor with explicit job-ID lists (macOS `seq` prints 2.9e+06 for large
  numbers). The MFA-backed SSH master expires: the user must run `ssh mlcloud-galvani`.
- Results: `lab.submission_clean.compare` (above); raw under `run_data/policies-20261007/raw/`;
  commit receipts with `git add -f` (run_data is ignored); STATUS entry per milestone.

## 8. Running at handoff (results to collect first)

- p4 MA official seed, cases 1/4 (2947917–24): ~09:00.
- x2 (2947981–96): MA second seed on Round 3 cases (to ~11:35) and **MA on fresh panel
  1 (to ~11:20) — the decision gate for MA** against the x1 449 controls.
- x3 (2948094–109): fresh panel 2, 449 vs MA, ~12:45–14:00.
If MA is clearly negative on fresh topologies, freeze MA (build, validator, `--run-local`)
as the upload candidate and keep improving in parallel; otherwise fix its strong-N losses
(higher native guarantee, final keep-native check) before structure work lands.

## 9. Prompt for the new thread

> Read `docs/research/2026-10-08-handoff-structure-generation.md`, then `STATUS.md`
> (October 7–8 entries) and `AGENTS.md`. Goal for the remaining days to October 15
> AoE: push the mean loss far below the current submission 449 by closing the
> *capability gap* — generating interferometer structures rather than only borrowing
> donor basins — while keeping the protocol (fresh exact-449 controls, matched seeds,
> Round 3 panel plus fresh-topology panels, replacement only with my approval).
> First: collect the running MA results (p4/x2/x3) with
> `lab.submission_clean.compare` and report the MA fresh-panel verdict. Then do a
> focused SOTA literature review in Chrome (I am logged into the IU online library)
> on AI-designed GW detectors (Urania/Differometor), GW detector topologies and
> quantum noise (signal recycling, filter cavities), multistart/QD/amortized
> initialization and inverse design; write `docs/research/2026-10-08-literature.md`
> with mechanisms mapped to our 3×3 grid and concrete experiments. Then implement the
> most promising structure-generation variants as anchored build variants with tests,
> smoke-test them on the real simulator, and schedule validation runs on Galvani
> (you are authorized to launch, monitor and retrieve r3diag-* jobs as in the handoff;
> keep ~36 lanes busy). Report concise updates with timetables; record milestones in
> STATUS.md and push to the private remote.
