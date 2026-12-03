"""Measure c2/c9 stock response around frozen centers across actual route roles."""
from contextlib import redirect_stdout
import hashlib
import json
from pathlib import Path
import sys
import time

import jax
import jax.numpy as jnp
import numpy as np
from dfbench.problems import UIFOProblem
from scipy.special import expit, logit

DATA = Path(".journal/2026-12-02-deeper-search/overnight/blind")
sys.path.insert(0,str(DATA.resolve()))
from run import Experiment

jax.config.update("jax_enable_x64", True)

PHASE_RADIUS = 1e-4  # existing fixed-power check
LOGIT_RADIUS = .02  # 2% odds change, for compare-and-describe only


def summarize(case):
    start_time = time.monotonic()
    inp = (DATA/f"input-{case}.json").read_bytes()
    item = json.loads(inp)
    archived = json.loads((DATA/f"result-{case}.json").read_bytes())
    assert archived["input_sha256"]==hashlib.sha256(inp).hexdigest()
    with redirect_stdout(sys.stderr):
        p = UIFOProblem(size=3,topology_seed=archived["seed"])
    x = np.asarray(archived["start"]["design"])
    exp = Experiment(p,item["template"],item["row"])
    assert exp.caps==p.power_thresholds and p.topology_string==item["topology"]

    def measure(v):
        assert np.all(v>=exp.bounds[0]-1e-12) and np.all(v<=exp.bounds[1]+1e-12)
        loss, cap, pw, h, qh = exp.probe(jnp.asarray(v))
        group = {k:float(pw[k].max())/t for k,t in exp.caps.items()}
        assert bool(cap)==(max(group.values())<=1.)
        return {"loss":float(loss),"feasible":bool(cap),"caps_utilization":group},np.asarray(h).ravel(),np.asarray(qh).ravel()

    state, h0, qh0 = measure(x)
    np.testing.assert_allclose(state["loss"],archived["start"]["loss"],rtol=0.,atol=1e-7)
    basis = exp.basis
    labels = ["/".join(it[:2]) for it in exp.axes]
    labels[:2] = ["arms_common","arms_diff"]
    output, columns = {}, []
    for c, name in enumerate(labels):
        arm, H, QH = [], [], []
        for sign in (-1,1):
            v = x.copy()
            for a,(component,prop,i) in enumerate(exp.axes):
                weight = basis[a,c]*sign
                if prop=="tuning":
                    z = x[i]+PHASE_RADIUS*weight
                    if z<exp.bounds[0,i] or z>exp.bounds[1,i]:
                        z = np.remainder(z+90.,180.)-90.
                    v[i]=z
                else:
                    v[i] = expit(logit(np.clip(x[i],1e-12,1-1e-12)) + LOGIT_RADIUS*weight)
            stats,Hk,Qk=measure(v)
            arm.append(stats|{"delta":stats["loss"]-state["loss"],
                              "transfer_norm_ratio":float(np.linalg.norm(Hk)/np.linalg.norm(h0)),
                              "quantum_referred_delta":float(np.mean(Qk-qh0))})
            H.append(Hk)
            QH.append(Qk)
        slope = (H[1]-H[0])/(2*np.linalg.norm(h0))
        columns.append(slope)
        output[name] = dict(minus=arm[0],plus=arm[1],relative_response_difference=float(np.linalg.norm(slope)),
                            q_ratio_change=float(np.mean(QH[1]-QH[0]))/2)
    real = np.vstack((np.asarray(columns).T.real,np.asarray(columns).T.imag))
    S = {n: np.linalg.svd(real[:,:n],compute_uv=False).tolist() for n in (2,5,len(labels))}
    return {"case":case,"seconds":time.monotonic()-start_time,"starting":state,
            "phase_radius_deg":PHASE_RADIUS,"reflectivity_logit_radius":LOGIT_RADIUS,
            "axes":output,"S_in_probe_units":S,"n_probes":1+2*len(labels)}


if __name__=="__main__":
    for case in sys.argv[1:] or ["c9","c2"]:
        print(json.dumps(summarize(case)),flush=True)
