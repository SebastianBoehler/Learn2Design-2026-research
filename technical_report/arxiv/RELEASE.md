# arXiv release checklist (technical report)

Prepared in October before the SPRIND embargo lifted; status updated December 11, 2026.

**State on December 11.** The embargo lifted on December 11. `main.tex` already sets `\embargofalse` and
`\newestfalse`. The research repository is public at the URL below as git remote `origin`; it was released in
place rather than through the fresh-history export of step 3, so the export and repository-rename steps no longer
apply. The fast solver is public as [difo](https://github.com/SebastianBoehler/difo). Nothing has been uploaded to
arXiv. Uploading and changing `CITATION.cff` each need the owner's explicit go.

## 1. Content
- [x] "Newest results" (Sec. 6.3; hidden with `\newestfalse`): fill with confirmed GX1/GM1 round-1 results (numbers first into
      `docs/publications/numbers.yaml`) or set `\newestfalse` in `main.tex`.
- [ ] `make check` reports no unregistered numbers (`make figures` re-renders figs/ from the poster generators; `make stats` prints the paired statistics); every number used has `verified:` in the registry
      (still unverified: `coarse_first.coarse_grid`, `coarse_first.official_30min`, `transfer.lock_width`,
      `physics.deep_design_mechanism`, `physics.unstable`, `competition.teams_below_zero`).
- [ ] Re-read for the reserved claim: no cross-family or general start-quality claim (that is the ICML paper's).

## 2. Embargo flags
- [x] `main.tex`: `\embargofalse` (removes the red "EMBARGOED DRAFT" banner).
- [ ] Repository: remove the embargo flags (21–26 files, see `docs/release/2026-10-30-release-readiness.md`) and
      set `embargo: public` for released entries in `numbers.yaml` only after the lift is confirmed in writing.

## 3. Public repository (exact URL is fixed by the printed poster QR; superseded by the in-place release)
- [ ] `make release-export OUT=<new dir>` produces the scrubbed fresh-history export; check `RELEASE_MANIFEST.json`
      and that no identity strings remain.
- [ ] **Conflict to resolve first:** the private full-history repository (git remote `private`) currently lives at
      exactly this URL. Rename it (e.g. `Learn2Design-2026-private`, update every checkout's `private` remote),
      then create a new, empty repository under the old name. Never flip the existing repository to public.
- [ ] Push the export as the first commit of **https://github.com/SebastianBoehler/Learn2Design-2026-research**
      (exactly this URL; the A1 poster QR points to it). Never push this private history there.
- [ ] Confirm the URL in `main.tex` (`\repourl`) resolves and shows the README before uploading to arXiv.
- [ ] Release the fast solver at the same time (done as difo); Zenodo DOI for the raw-data archive; MP4s as a GitHub Release.
- [ ] Licence notices: `THIRD_PARTY_NOTICES.md` (organizer MIT, Imbernoulli MIT), `ParallelAdamSubmission` wrappers in
      `lab/`, a licence file for `fastsim3/vendor`.

## 4. CITATION.cff (in the export)
- [ ] `title`: "From solved designs to unseen detectors: transfer-started search for gravitational-wave detector design"
- [ ] `repository-code`: the URL above; `version`; `date-released`: release day.
- [ ] `preferred-citation`: type `article`, the arXiv identifier and URL once assigned (update after step 5).

## 5. arXiv
- [ ] Primary category `physics.ins-det`; cross-lists `cs.LG`, `gr-qc`. Licence: CC BY 4.0.
- [ ] `make arxiv` builds `arxiv-upload.tar.gz` (main.tex, main.bbl, eight PDF figures in figs/; pdflatex, no shell-escape).
      Compile the tarball once in a clean directory before uploading.
- [ ] Metadata: title and abstract from `main.tex`; comments "Technical report, Learn2Design 2026 challenge entry;
      code at https://github.com/SebastianBoehler/Learn2Design-2026-research".
- [ ] After the ID is assigned: update `CITATION.cff`, the repository README and `docs/publications/README.md`.
