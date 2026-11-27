"""Print `ctl` if ARM is decision-equivalent to the matched ctl run at its 0.33 check, else `run` (missing or failed
ctl result -> `run`). Used by galvani/next.sh.   python equiv.py ARM CTL_RESULT_JSON MARGIN"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plan import same_at_033  # noqa: E402

arm, path, margin = sys.argv[1], Path(sys.argv[2]), float(sys.argv[3])
r = json.loads(path.read_text()) if path.exists() else {}
print("ctl" if same_at_033(arm, r, margin) else "run")
