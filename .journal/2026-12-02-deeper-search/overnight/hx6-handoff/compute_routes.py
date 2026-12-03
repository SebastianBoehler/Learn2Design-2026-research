"""Compute HX6 round-two route diagnostics on copied coordinator data only."""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil

from lab.hx6 import metrics as M

HERE=Path(__file__).parent
ORIGINAL=Path("/Users/sebastianboehler/Documents/GitHub/l2d-hx6")

def run(arm):
    original=ORIGINAL/arm/"hx6-lab"
    work=HERE/arm/"lab"
    work.mkdir(parents=True,exist_ok=False)
    for name in ("raw","_hx6","diag","atlas","runs.jsonl","queue.jsonl","ideas.jsonl"):
        source=original/name
        if source.is_dir():
            shutil.copytree(source,work/name)
        elif source.is_file():
            shutil.copyfile(source,work/name)
    project=work/"_hx6/project.json"
    cfg=json.loads(project.read_bytes())
    for slot in [cfg.get("galvani",{}),*cfg.get("clusters",{}).values()]:
        if isinstance(slot,dict) and "lab_max_inflight" in slot:
            slot["lab_max_inflight"]=0
    project.write_text(json.dumps(cfg,indent=2))
    case=json.loads((HERE/f"{arm}-r02.json").read_bytes())
    scores=case["coordinator_scores"]
    scores["basins_1200"]=M.lab_json(work,"basins",case["batch"],"--at","1200")
    scores["gate"]=M.gate_of(scores,1200)
    with (HERE/f"{arm}-route-gate.json").open("x") as f: json.dump(scores,f,indent=2)
    print(arm,scores["gate"],flush=True)

if __name__=="__main__":
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(run,("A2","B2","C2")))
