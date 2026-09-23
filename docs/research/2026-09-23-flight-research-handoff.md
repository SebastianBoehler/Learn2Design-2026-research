# Flight research and experiment schedule handoff

Prepared September23,2026 at09:05 Asia/Shanghai. This note is a historical handoff;
STATUS is the live authority. User explicitly requested a new task in this project,
**gpt-6-astra, high reasoning**, with all further extraction, research, persona work,
implementation and scheduling happening there. No new campaign has been launched.

## Current request and timing

Extract compact full best-feasible loss curves and useful mechanism summaries from
the eight completed overnight runs. Compare against native and fixed+Adam, including
early advantages, crossovers, plateaus and late improvement. User authorizes these
small transfers now; full parameter/gradient arrays remain deferred until hotel Wi-Fi.

Then use four expert personas to invent substantially redesigned complete search
policies from first principles. Existing methods and results are evidence, not a
menu or an obligation to make incremental changes. Identify enough useful distinct
approaches for a durable schedule while the user flies from China to Germany.

User's controlling return time: **Thursday September24,2026 at10:00 Europe/Berlin**
(CEST, UTC+2), equivalent to08:00UTC /16:00Asia/Shanghai. They also spoke an ambiguous
09:40 Chinese arrival time before correcting to Thursday10:00 German; use the latter
and state this assumption. Desired first launch approximately09:30Shanghai September23.
That is **30.5hours**, not48hours. Start time is aspirational: complete essential
implementation, scientific/runtime checks and exact source freeze before launch.
Preserve full four-hour scored arms; do not shorten them to fit an arbitrary clock.
Clarify whether small finish overrun is acceptable when building the timetable.

Clarify desired concurrency early in the new task while doing independent work.
Recent schedule used three initial lanes and two final extensions, but this new
request does not explicitly set a lane count. Do not invent permission for six or
ten lanes. There is **no standing cumulative GPU-hour cap**: authorization is per
experiment/schedule. User has requested a new schedule through the stated time;
resolve its material size and freeze a concrete plan, without repeated approvals
for already authorized steps. Include setup and validation overhead in estimates.

The laptop will be offline during travel. Submit all authorized work through durable
Slurm dependencies/controllers; no hidden local process or desktop heartbeat can
keep disconnected scheduling alive. Earlier user explicitly disabled heartbeat.
Do not create a monitor merely to fill this gap. No automatic repairs, retries,
new methods, reallocations or extra compute beyond the frozen authorized schedule.

## Read order and compact context

1. Root AGENTS.md and STATUS.md.
2. docs/submission.md, docs/scoring.md, submissions/current/manifest.json.
3. docs/agents/research-approach.md and current STATUS evidence links.
4. This handoff and docs/research/evidence/2026-09-23-overnight-endpoints.json.
5. Relevant source-specific preregistrations under lab/; catalog via its README.

Do not load the entire experiment catalog, long archived STATUS, expired schedules
or research_artifact/PAPER.md as current constraints. That paper is an EXP076 snapshot;
the living paper is technical_report/main.tex. Dates and historical family-stop
labels never supply new launch authority or permanent algorithm prohibitions.

## Latest reported results

All eight science jobs and eight probes completed with Slurm COMPLETED/exit0:0.
Verified September23 around08:51Shanghai using exact receipt identities and script
hashes. Last jobs ended08:43:26/08:45:38. These are reported four-hour endpoints;
full local raw replay and closure remain pending. Lower is better.

| Method | 423 | 424 |
|---|---:|---:|
| Native Adam | 0.3566827047954641 | 0.15167487074229605 |
| Fixed proposals + Adam | -0.2065099613081312 | 0.18724516197452132 |
| BASIN | 0.3322609333 | 0.1609305742 |
| QN | 0.6673146195 | 0.4152284485 |
| RELAX | 0.4306307806910952 | 0.15883655857978224 |
| EXCHANGE | 0.40297765902751176 | 0.31879785489650586 |
| SPG | 1.7870410358425768 | 0.5478035679080479 |
| MATURE | 0.4311996213382618 | 0.1568636981087829 |

All four new policies lose to native on both development cases. MATURE/RELAX are
close on424 but appreciably worse on423. Fixed+Adam remains strongest on423, native
on424; no architecture has shown robust dominance here. This does not prove an
Adam ceiling, a unique physical explanation or generalization to hidden topologies.
Do not replace exact source-bound full values with rounded table approximations.

First-wave complete curves were checked remotely against result hashes and feasible
endpoints, source/stamps; see docs/research/evidence/2026-09-23-first-wave-endpoints.json.
SPG423 stopped improving at20.32min; RELAX423 and EXCHANGE424 improved near the end.
Second-wave/MATURE curves have NOT yet been extracted or compared. Best-so-far loss
cannot worsen: distinguish worsening instantaneous samples from stalled incumbents.

## Exact campaigns and retrieval pointers

Cluster galvani, alias mlcloud-galvani, Slurm user gfh527, account gehler,
partition a100-galvani, normal QOS. Read docs/operations/mlcloud.md before connecting.
SSH was authenticated at08:51; verify again rather than assume persistence.

| Campaign | Science jobs | Source SHA-256 |
|---|---|---|
| landscape-search | 2906302 RELAX423;2906320 RELAX424;2906318 EXCHANGE424;2906325 EXCHANGE423 | 40f8e534af9596685ea46ce07f4a246806d1c3d11fceca3cb40809a54d37d808 |
| projected-search | 2906323 SPG423;2906326 SPG424 | cb1904c5ef4b7bf3f1294c51219a9ba921a05274572528702b8d0cc15b765482 |
| maturation-search | 2906444 MATURE423;2906492 MATURE424 | 9a5633c52a0ef0fe198fc87b47064b233c0aa8ebd39ac438039dbfbed40daead |

For each campaign, run_data/<campaign>/deployment.json binds remote root and exact
local identity ledgers. Read-only observe.py retains bounded scheduler/result/log
summaries; never rerun dispatch scripts. Morning observations:
- landscape-search/observation-20260923-005140.json
- projected-search/observation-20260923-005141.json
- maturation-search/observation-20260923-005124.json
All paths above are under run_data/. Source bundles/receipts also have a tracked
backup in research_artifact/evidence/overnight-20260922/manifest.json.

Full native/fixed controls: run_data/fixed-replication/retained-20260922/arms/.
QN/BASIN all352 files /1,565,048,475bytes verified locally previously; see STATUS.
Current full local new curves: only RELAX423 and EXCHANGE424, under
run_data/landscape-search/first-results-20260923/landscape-search-{0,2}/arms/{0,2}/.
Compact first-wave remote extraction:
run_data/landscape-search/read-first-endpoints.py and
first-results-20260923/remote-endpoint-verification.json. Extend carefully to the
five remaining arms, verifying identities/hash stamps and all curve points remotely.
Extract all incumbent improvement times/losses, not merely coarse sampled cutoffs;
this produces tiny complete incumbent curves while preserving full raw remotely.
Include scored-clock origin, actual feasible count, final endpoint, last improvement,
full result/curve hashes and selected activation/runtime summaries. No Objective
calls or intensive raw-array replay on login nodes. Do not transfer gigabyte arrays.

Bulk helper run_data/landscape-search/pull-first-results.py was STOPPED by request.
Progress status paused_by_user; local PID52504 is historical, not current authority.
Two summary sets verified; projected summary interrupted; no raw stage completed.
Never invoke this helper automatically now. User will switch to hotel Wi-Fi later.
At eventual closure account GPU time once under usage.lock, remove only matching
reservations, validate full source-specific replay, retain all original failures,
update STATUS/catalog. Raw retention and accounting are not yet closed for these8arms.

## Four personas and evidence discipline

Use Astra high reasoning for the task and requested expert work. Explicit roles:
- Kernel/GPU systems engineer: JAX/XLA, batching, memory, synchronization, useful
  progress per wall-clock second, exact evaluator cost rather than guessed bottlenecks.
- Physicist: gravitational-wave interferometry, quantum noise, coherent waves,
  optomechanical back-action, resonance and public power feasibility.
- ML researcher/engineer: learned search policies, topology-conditioned proposals,
  meta-learning, acquisition cost, continuation value, distribution shift and splits.
- Theoretical mathematician: constrained nonconvex geometry, coordinate charts,
  trust metrics, numerical conditioning and assumptions behind convergence claims.
Use domain-specific terminology for search and prompts, but require operational
mapping to the actual public Objective. First principles, systems thinking, competing
explanations, falsifiers and complete policy definitions; no speculative rank claims.
If only3 child slots fit, stage the fourth; four distinct reviews are still required.

Give all reviewers the SAME new curve/evidence packet before interpreting this batch.
Ask each for2 or3 distinct coherent policies, cost, expected observable signature,
strongest-control comparison and a decisive later ablation. Reconcile overlaps and
prioritize genuinely different hypotheses. Do not schedule every attractive analogy.
Use existing controlled cases efficiently for development, but reserve untouched
cases/repeats for credible generalization and uncertainty. Family novelty alone is
not progress; learning from a complete policy failure is still useful.

A10–45min screen tests mechanics/prefix only, not competition-budget performance.
Full four-hour arms are needed for endpoint claims. Early curves are descriptive;
known rank reversal forbids naive short-loss elimination. Runtime/memory/API failure
is a legitimate mechanics stop; exact policy performance remains scoped to its cases.
Current submission213 stays untouched. No public topology editing, private simulator
calls or custom raw JIT before logging. Public context initialization/pretrained
assets are allowed; do not invent stricter rules. Use only real feasible logging.

## Literature access and prior research

The four fresh full-text reviews and synthesis are docs/research/2026-09-23-fulltext-*.md.
Earlier six perspectives: docs/research/2026-09-22-six-perspective-research-review.md.
They are hypotheses from before the morning batch, not evidence that new ideas work.
Themes: public aux power-Jacobian geometry; conditional source-amplitude blocks;
local learned proposal admission; continuation-aware allocation; joint learned priors.
No obligation to choose those themes over a better first-principles redesign.

Personas request exact papers and scientific questions from the coordinator. Root
uses the university-authenticated in-app browser to retrieve full text, then shares
local material/provenance. Search does not inherit browser authentication. Nature
access verified via Universitätsbibliothek Tübingen for Cao2022 and Klimesch2026;
not assumed for every publisher. Ignored full article bodies and access.json:
run_data/literature-access-20260923/. Tracked provenance in docs/research/evidence/.
Keep licensed bodies out of GitHub; commit citations and original analysis only.
Open author manuscripts are valid primary sources when version/access depth is clear.
China internet is very slow; timeouts do not prove paywalls or regional blocking.
Bound retries and do not let unavailable literature block independently useful work.

Outstanding central retrieval requests are recorded in the fulltext synthesis:
Ambichl PRL119033903; Golub/Pereyra variable projection; published Turpin2018;
Woźniak2025 mutual-information detector design. Publisher pages loaded partially,
failed or showed security verification. Do not claim full methods read for these.
Cao/Bouchet optical Fisher eigenmodes require measured field operators, absent from
our scalar/aux interface. Public grouped powers have switching branches; linear
carrier fields do not make full sensitivity or grouped powers globally quadratic.

## Repository and user-facing output

Saved project directory contains the ignored evidence needed for this task. Work
there; do not create a detached checkout without ensuring it can access this evidence.
Git main/private remote: SebastianBoehler/Learn2Design-2026-research. Organizer origin
is NOT the research push target. Latest parent commit9c636bc precedes this handoff.
System git/make encounters Xcode licence refusal. Use GitHubDesktop bundled git with
its matching GIT_EXEC_PATH/PATH; never accept an OS licence on the user's behalf.
Direct .venv/bin/python focused checks work. Respect unrelated changes and logical
checkpoints; new code files roughly<=300lines. Do not refactor frozen history.

Deliver compact curve comparison, four reviews and synthesis, then a concrete
calendar of full four-hour experiments with source/job receipts and dependencies.
User wants actual prepared/scheduled work, not an ideas-only report. Confirm each
new run starts correctly and continuation survives disconnect. Report what is
verified versus planned; leave bulk transfer, paper publication and submission alone.
