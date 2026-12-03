"""Bounded local comparison of carrier/transfer phase corrections on the exposed c9 source."""
from contextlib import redirect_stdout
import json
from pathlib import Path
import sys
import time

import jax
import jax.numpy as jnp
import numpy as np
from dfbench.problems import UIFOProblem
from scipy.special import expit, logit

DATA = Path('.journal/2026-12-02-deeper-search/overnight/blind')
sys.path.insert(0,str(DATA.resolve()))
from run import Experiment

jax.config.update('jax_enable_x64', True)


def main():
    start = time.monotonic()
    r = json.loads((DATA/'result-c9.json').read_bytes())
    inp = json.loads((DATA/'input-c9.json').read_bytes())
    with redirect_stdout(sys.stderr):
        p = UIFOProblem(size=3,topology_seed=r['seed'])
    assert p.topology_string == inp['topology']
    exp = Experiment(p,inp['template'],inp['row'])
    x = np.asarray(r['start']['design'])
    idx = {tuple(pair):i for i,pair in enumerate(p.optimization_pairs) if len(pair) == 2 and isinstance(pair[1],str)}
    x[[idx['boundary01','db'],idx['boundary01','angle']]] = [10.0,90.0]
    hscale = 1.
    count = 0

    def evaluate(v):
        nonlocal count
        count += 1
        loss, cap, pw, h, qh = exp.probe(jnp.asarray(v))
        ps = {k:np.asarray(pw[k]).ravel()/t for k,t in exp.caps.items()}
        h = np.asarray(h).ravel()/hscale
        feature = np.concatenate((h.real,h.imag,*(a / np.sqrt(len(a)) for a in ps.values())))
        return {'loss':float(loss),'feasible':bool(cap),'groups':{k:float(a.max()) for k,a in ps.items()},
                'quantum_referred_db_20':float(20*np.asarray(qh).mean())},feature

    _, f = evaluate(x)
    hscale = np.linalg.norm(f[:2*len(p.frequencies)])
    base, f0 = evaluate(x)
    phase_ids = [i for _,prop,i in exp.axes if prop == 'tuning']
    couplers = [(name,i) for name,prop,i in exp.axes if prop == 'reflectivity' and name in (exp.axes[3][0], exp.axes[4][0])]
    assert len(phase_ids) == 5 and len(couplers) == 2
    probe_radius = 1e-4

    def adjust(v, dq):
        y = v.copy()
        for i, d in zip(phase_ids, dq, strict=True):
            value = y[i] + d * probe_radius
            if value < exp.bounds[0,i] or value > exp.bounds[1,i]:
                if str(p.optimization_pairs[i][0]).startswith('m'):
                    value = (value+90.)%180.-90.
                else:
                    raise ValueError('only mirrors can wrap')
            assert exp.bounds[0,i] <= value <= exp.bounds[1,i]
            y[i] = value
        return y

    cols = []
    for unit in np.eye(len(phase_ids)):
        _, plus = evaluate(adjust(x,unit))
        _, minus = evaluate(adjust(x,-unit))
        cols.append((plus-minus)/2)
    jac = np.stack(cols,axis=1)
    out = []
    for name,i in couplers:
        for d in (-.08,-.02,.02,.08):
            y = x.copy()
            y[i] = expit(logit(y[i])+d)
            before, fy = evaluate(y)
            move = np.linalg.lstsq(jac,f0-fy,rcond=1e-3)[0]
            move /= max(1.,np.max(np.abs(move))/2)
            arms=[]
            for k in (0.,.5,1.):
                a, fa = (before,fy) if k == 0 else evaluate(adjust(y,k*move))
                dh = fa[:2*len(p.frequencies)]-f0[:2*len(p.frequencies)]
                arms.append(a|{'phase_step_scale':k,'complex_residual':float(np.linalg.norm(dh)),
                               'joint_residual':float(np.linalg.norm(fa-f0))})
            out.append({'coupler':name,'logit_delta':d,'phase_delta_degrees':(move*probe_radius).tolist(),'arms':arms})
    print(json.dumps({'base':base,'probes':count,'seconds':time.monotonic()-start,'trials':out},indent=2))


if __name__ == '__main__':
    main()
