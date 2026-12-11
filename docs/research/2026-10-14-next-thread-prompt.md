You are taking over the Learn2Design-2026 research in this checkout

**Correction (2026-12-11).** Submission 540 and the action list belong to the October 14 handoff. The final submission was 629, which scored −0.418 and placed 13th of 110. [Final result](../../STATUS.md#readout-as-of-december-11-2026)

(/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026; use it, not a fresh clone — much evidence is gitignored
under .journal/ and run_data/). Read AGENTS.md, then docs/research/2026-10-14-handoff.md end to end (do its
"First action" section immediately: stage the fixed clean-room screens and restart the SSH keepalive), then
.journal/day-review-20261011/fable-log.md from Oct 13 20:00 onward (newest at the bottom) and the syntheses in
.journal/day-review-20261011/debate2/, debate3/, debate4/ and cleanroom/. Deadline: Fri 16 Oct 2026 13:59:59 Berlin
(15 Oct AoE); only the last valid upload counts. Submission 540 (candidate L, attributed) is the current checkpoint.

Goal: outrank #1 (−0.540 on Round 3) by a margin and push toward the theoretical limit of the challenge
(estimated −0.75…−0.95 for this grid). Rank 1 is a checkpoint, not the target.

Work plan, in order:
1. Read out what finished: the clean-room equivalence screens (initCR2 / initCRnn2 vs initLC16 on P2), LC16 stage 2
   (malLC16p4 vs malLp4, rule in the handoff §4), donor factory 1 (factory1), using tools/remote_pull.sh,
   tools/hread.py, tools/screen_read.py. Apply the predeclared rules exactly.
2. Take a step back: review the codebase and the repo's evolution of understanding (debate4/evolution.md as a start) —
   what the breakthroughs were (public donors, own deep-design library, library-majority admission, harvest, exact C4
   rotations) and how we achieved them; what was believed and overturned; which inherited or self-imposed settings
   may still block a large gain.
3. Do a fresh state-of-the-art literature search based on the latest results (verify every citation): producing deep,
   generalising designs on new instances — archives/quality-diversity, warm-start transfer, amortised or learned
   initialisation, component/motif transfer, multi-fidelity search, AI-designed interferometers.
4. Have independent personas (GW/optomechanics physicist, optimization engineer, statistician, ML/transfer
   researcher, systems/ops engineer, data scientist) review our FULL raw data (tools/*.jsonl, retained histories under
   run_data/day-review-20261010/deployments/*/retained/, tools/scratch-carryover/ admission dataset, official Round 3
   CSVs) and debate on a shared message board: .journal/day-review-20261011/debate5/BOARD.md (each persona posts,
   reads others' posts and replies with objections and concessions over at least two rounds; a moderator synthesis
   records the resolved plan). Focus: how to produce the most and deepest high-quality, generalising donor designs
   in the remaining time (donor factory 2: which topologies, 4 h vs 8 h, lean/sealed designs, re-optimising top
   generalists, rotations, feature priors), and what else could close the remaining gap to rank 1 and beyond.
   Reason like a scientist and an engineer, from first principles, with systems thinking; keep claims matched to the
   measured horizon; prefer efficient, high-throughput designs.
5. Execute the resolved plan into all free Galvani lanes (≤36 jobs; keep them full until the deadline if demand
   allows) through the existing controller tooling; state the decision-changing check for each run; 1 h truncated
   screens (init/truncate_pkg.py, or the clean-room TRUNCATE_S hook) for first-hour changes, paired 4 h stages
   before anything ships.
6. Build the final package (clean-room code if it passed equivalence, else the attributed LC16 family, plus the final
   harvested + rotated library), confirm it on fresh panels, validate the exact bytes on an H100 (RunPod balance
   ≈$5.67 reserved; runpodctl is configured; confirm the pod config with me first), prepare the upload folder
   (byte-identical zip, upstream validator, UPLOAD.md) and ask me to upload by Oct 16 morning.

Rules: two seeds/paired contexts plus an outcome-blind cohort before calling a jump; predeclare each decision rule
before its data; never cancel released jobs without my explicit OK for exact IDs; never upload without my explicit
approval; every upload of derived code carries the attribution header + THIRD_PARTY_NOTICES.txt (see memory
"attribution-cleanroom"); the final should be the clean-room rewrite if it is equivalent. Slurm job age outweighs
small nice values — use nice ≥10,000 for low-value leftovers and check ordering after each staging. The SSH MFA
master dies after ≈6.5 h — ask me to re-authenticate in a terminal tab when needed. Give me short status updates and,
when I ask for a report, a PDF with plots.
