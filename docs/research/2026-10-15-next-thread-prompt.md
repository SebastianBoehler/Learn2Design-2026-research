You are taking over the Learn2Design-2026 research in this checkout

**Correction (2026-12-11).** Submission 557 and the action list belong to the October 15 handoff. The final submission was 629, which scored −0.418 and placed 13th of 110. [Final result](../../STATUS.md#readout-as-of-december-11-2026)

(/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026; use it, not a fresh clone — evidence is gitignored under
.journal/ and run_data/). Read AGENTS.md, then docs/research/2026-10-15-handoff.md end to end, then the last entries of
.journal/day-review-20261011/fable-log.md (Oct 15).

Deadline: Fri 16 Oct 2026 13:59:59 Berlin; only the last valid upload counts; uploads are always my action.
Submission 557 (CR-lean, clean-room) is current. Leading candidate S2f (commit + fresh moments, df57d7f0…) is staged in
submissions/candidate-CRlean-S2f-20261015/; runner-up S2 (9d792b42…).

Do, in order:
1. Ask me to re-authenticate SSH (Galvani, then Ferranti) in a terminal tab; I type MFA myself. Restart keepalives.
2. Pull all overnight results (Galvani sbatch runs s2fd/s2e/s2fe/s2fr; Ferranti H100 runs) and apply the predeclared
   rules in handoff §2 exactly (tools/commit_read.py plus the direct-pair read). Report a short table.
3. Finalise the winner's upload folder (byte-identical zip, upstream validator, manifest with evidence), make a short
   PDF report with plots, and ask me to upload by ≈11:00. Never upload yourself.
4. Keep the clusters busy only with work that could still change the pick; otherwise let them drain.

Rules: all code clean-room (no legacy/copied/dead code); pair new methods only with existing runs on the same contexts;
predeclare rules before data; never cancel released jobs without my explicit OK for exact IDs; use only the sbatch chains
(galvani-sb/, ferranti/) — the Galvani srun gap-fill tooling failed in the Oct 15 controller outage. Short status
updates, plain language.
