"""Audit whether the slot pilot and BASE reached identical histories at commit."""
from pathlib import Path
import json
import re
from statistics import mean

import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.special import expit

from check_screens import RAW, curve_value, load_batch


def event(root, case):
    path = root/f"{case}.err"
    return re.findall(r"basin-slot: (\d+) -> (\d+), merit ([^ ]+)$",path.read_text(),re.M)


def state(batch, case):
    with np.load(RAW/batch/(case+".rec")/"chains.npz") as a:
        n=a["live"][0]
        return float(a["t"][0]), expit(a["z"][0][n].astype(float)),a["merit"][0][n]


if __name__=="__main__":
    pilot = "b091-i055-screen-leo"
    controls = ["b088-i000-screen-leo","b090-i000-screen-leo"]
    raw = load_batch(pilot)
    matched = {k:(b,r) for b in controls for k,r in load_batch(b).items()}
    report = []
    for case,r in sorted(raw.items()):
        c_name,c=matched[case]
        assert (r["topology_seed"],r["optimizer_seed"],r["budget"],r["cluster"]) == (
                c["topology_seed"],c["optimizer_seed"],c["budget"],c["cluster"])
        ta,sa,ma=state(pilot,case)
        tb,sb,mb=state(c_name,case)
        c0=min(ta,tb)-1e-6
        before=curve_value(r,c0)-curve_value(c,c0)
        after=curve_value(r,1200)-curve_value(c,1200)
        cost=np.sqrt(np.mean((sa[:,None,:]-sb[None,:,:])**2,axis=-1))
        i,j=linear_sum_assignment(cost)
        report.append({"case":case,"control_batch":c_name,"replacement":event(RAW/pilot,case),
                       "commit_seconds":[ta,tb],"delta_before_either_commit":before,"delta_1200":after,
                       "best_bijective_chain_RMS_distances":cost[i,j].tolist(),
                       "commit_merit_best":[float(ma.min()),float(mb.min())]})
    for subset in (True,False):
        selected=[r for r in report if bool(r["replacement"])==subset]
        assert len(selected)==3
    print(json.dumps({"cases":report,"summary":{replaced:{k:mean(r[k] for r in report if bool(r["replacement"])==replaced)
                                              for k in ("delta_before_either_commit","delta_1200")}
                                               for replaced in (True,False)}},indent=2))
