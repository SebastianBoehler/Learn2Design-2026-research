Talk and poster for the Learn2Design session, NeurIPS Sydney, Fri 11 Dec 2026 (session 8:00-10:15 AEDT, C4.2; posters 9:30).

- `workshop-presentation/` — FINAL talk, "How we approached Learn2Design 2026", 23 slides, about 13.5 min (rehearsal Dec 10).
  - Workshop export: `workshop-presentation/out/Learn2Design-Presentation-Sebastian-Boehler.pdf` (static end states). The adjacent `.pptx` includes the speaker notes.
  - Rebuild with `python3 docs/talk-20261211/workshop-presentation/build.py` (system Python with Playwright). Slide text lives in `workshop-presentation/slides.py`, notes in `workshop-presentation/talk_notes.py`.
  - `lib/` holds the chart and animation modules, `src/` the older HTML slides some figures are drawn from, and `evidence/` the data behind the lock census and circulator comparison (cited in `docs/publications/numbers.yaml`).
  - The deck is the December 11 workshop record. The reskeep256 results are eight four-hour Objective-clock draws
    on the same ten Round 4 topologies. Their means fall between the official fourth and fifth scores, including in
    the fixed 600 s overhead sensitivity check. They ran with our fast solver on our A100 and H100 clusters, not in the
    organizers' evaluation, so the slide's fifth-place phrasing is a cross-solver, cross-hardware comparison, not a placement. See the [claim ledger](../publications/preprint-202612/claim-ledger.md)
    for the comparison's scope.
- `poster/A1/` — FINAL A1 poster (61×85 cm), ordered Nov 29 as matte fabric; print file `poster/A1/poster-print-outlined.pdf` (commit 00a4716e). The right QR points to the [public repository](https://github.com/SebastianBoehler/Learn2Design-2026-research).
  The printed poster retains its original caption. Its split result is −0.472 at 30 min and −0.692 at four hours of
  local Objective time. The old placement claim was withdrawn on December 3. See the
  [claim ledger](../publications/preprint-202612/claim-ledger.md) for the chronology and compile-time comparison.
