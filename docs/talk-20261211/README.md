Talk and poster for the Learn2Design session, NeurIPS Sydney, Fri 11 Dec 2026 (session 8:00-10:15 AEDT, C4.2; posters 9:30).

- `workshop-presentation/` — FINAL talk, "How we approached Learn2Design 2026", 23 slides, about 13.5 min (rehearsal Dec 10).
  - Send or present `workshop-presentation/out/Learn2Design-Presentation-Sebastian-Boehler.pdf` (static end states; the `.pptx` next to it shows the same images plus speaker notes).
  - Rebuild with `python3 docs/talk-20261211/workshop-presentation/build.py` (system Python with Playwright). Slide text lives in `workshop-presentation/slides.py`, notes in `workshop-presentation/talk_notes.py`.
  - `lib/` holds the chart and animation modules, `src/` the older HTML slides some figures are drawn from, and `evidence/` the lock scan and circulator data behind slides 6 and 21 (cited in `docs/publications/numbers.yaml`).
  - Every slide number was checked against the runs on Dec 9 and 10. Earlier deck versions (HTML deck, variants, style boards, Dec 6 export) were deleted on Dec 10 so that no outdated version gets sent; they remain in git history before that commit.
- `poster/A1/` — FINAL A1 poster (61×85 cm), ordered Nov 29 as matte fabric; print file `poster/A1/poster-print-outlined.pdf` (commit 00a4716e). Right QR → github.com/SebastianBoehler/Learn2Design-2026-research (make public with the technical report before Dec 11, after the embargo check).
