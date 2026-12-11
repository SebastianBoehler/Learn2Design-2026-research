# Errata to the submitted technical report (2026-12-11)

`report.tex` and `Boehler_s_boehler_Learn2Design2026_technical_report.pdf` stay exactly as emailed to the organizers
on 2026-10-29. The corrections below come from the claim-to-receipt audit
(`docs/publications/preprint-202612/claim-ledger.md`); the maintained version is `technical_report/arxiv/main.tex`.

| Where | Submitted text | Correct statement | Evidence |
|---|---|---|---|
| `report.tex:76` | "Keyed by component, a design transplants onto any topology; unmatched properties take the donor's median." | A design transplants by parameter key (cell position and property), whatever component sits at that cell on the target; a key the donor lacks takes the donor's median for that property, or the midpoint of its bounds if the donor has none. | `run_data/submission-CRlean-S2fT-final-20261016/submission.py:143-156`; ledger B2 |
| `report.tex:79-80` | "the best 80 transplants run 30 more and the best 16 another 40" | Correct as written. The cuts keep 96 and then 32 candidates in total, of which the 16 random starts are always kept, so 80 and then 16 transplants. | `submission.py:57`, `cut_alive`; ledger B2 |

Numbers outside the method description (rank 13 of 110, mean −0.418, the leaders' −0.935/−0.915/−0.904) reproduce
from the organizers' raw (ledger A1–A3). The report's later sections (B6, E10, U4 in the ledger) rest on historical
inventories that the audit could not re-derive from raw one by one; they are marked UNVERIFIABLE there, not wrong.
