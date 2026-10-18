# Submissions

Manifests record every Codabench upload (`current/`, `history/`) and every staged
candidate (`candidate-*/`). Their `zip_path`/`source_path` fields point at the original
raw receipts under `run_data/`, which stay untracked and authoritative.

Tracked copies of the uploaded packages (byte-identical, hashes checked on 2026-10-18):

| Directory | Codabench | Package | ZIP SHA-256 | `submission.py` SHA-256 |
|---|---|---|---|---|
| [`final-629/`](final-629/) | 629, final (rank 2) | CR-lean S2fT | `9e811bf0…e812f3` | `259556f4…cb1294` |
| [`checkpoints/598-S2f/`](checkpoints/598-S2f/) | 598 | CR-lean S2f | `df57d7f0…57c5a8` | `dac972b3…c38b21f` |
| [`checkpoints/557-CRlean-LC16/`](checkpoints/557-CRlean-LC16/) | 557 | CR-lean + LC16 library | `40f04707…fad` | `d41ba11f…c7745` |

Each ZIP contains `submission.py`, `requirements.txt` and `assets/endpoint_library.json`.
`final-629/` also holds the portal receipt, screenshots and the audit logs from upload day
(sources: `run_data/final-upload-20261016/`, `run_data/submission-CRlean-S2fT-final-20261016/`).
Packages from 557 on are clean-room implementations; earlier packages shipped the MIT notice
of the Imbernoulli entry they derived from (see `../THIRD_PARTY_NOTICES.md`).

Check the final package:

```bash
shasum -a 256 submissions/final-629/learn2design-submission-CRlean-S2fT-final.zip
.venv/bin/python tools/validate_submission.py submissions/final-629/learn2design-submission-CRlean-S2fT-final.zip
```
