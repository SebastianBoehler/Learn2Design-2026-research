"""Compare in-bounds mass intervention and absolute signal/noise on paired R4 designs."""
from contextlib import redirect_stdout
import json
from pathlib import Path
import sys

import jax
import jax.numpy as jnp
import numpy as np
from dfbench.problems import UIFOProblem
from differometor.components import signal_detector
from differometor.simulate import simulate

ST1=Path('.journal/day-review-20261011/fused2/data/st1-20261128/finals.jsonl')
DATA=Path('.journal/2026-12-02-deeper-search/overnight/blind')
DX1=Path('.journal/day-review-20261011/fused2/data/dx1-20261130/designs/d10-pol-s-best.jsonl')
jax.config.update('jax_enable_x64', True)


def measure(case, row):
    with redirect_stdout(sys.stderr):
        p=UIFOProblem(size=3,topology_seed=row['topology_seed'])
    archived=json.loads((DATA/f'result-{case}.json').read_bytes()) if case in ('c2','c9') else None
    if archived is not None:
        assert archived['seed']==row['topology_seed']
    pairs=p.optimization_pairs
    im=np.asarray([bool(isinstance(x[-1],str) and x[-1]=='mass') for x in pairs])
    ub=np.asarray(p.bounds[1])
    f=np.asarray(p._frequencies).ravel()
    floor=p._signal_floor
    target=np.asarray(p._target_sensitivities).ravel()

    @jax.jit
    def probe(x):
        def extract(arrays,idx):
            c,s,q=simulate(**dict(arrays,optimized_parameters=x))
            v=signal_detector(c,s)[idx]
            return v[0]-v[1] if p._homodyne else v[0],q
        h,q=extract(p._q_arrays,p._q_metadata[0])
        a,_=extract(p._ampl_arrays,p._ampl_metadata[0])
        n,_=extract(p._freq_arrays,p._freq_metadata[0])
        _,aux=p.objective_function_aux(x)
        return h,q,a,n,aux['sensitivity_loss'],aux['is_feasible'],aux['power_values']

    def score(x):
        h,q,a,n,loss,feasible,power=probe(jnp.asarray(x))
        h,q,a,n=[np.abs(np.asarray(z)).ravel() for z in (h,q,a,n)]
        h,a,n=[np.maximum(z,floor) for z in (h,a,n)]
        total=np.sqrt(q*q+(a*4e-9)**2+(n*f*1e-8)**2)
        v=np.log10(total/(h*target))
        np.testing.assert_allclose(float(loss),v.mean(),rtol=0.0,atol=1e-10)
        out={'loss':float(loss),'feasible':bool(feasible),'caps':{k:float(w.max()) for k,w in power.items()},
             'log_gw':float(np.log10(h).mean()),'log_detector_q':float(np.log10(q).mean()),
             'log_detector_total':float(np.log10(total).mean()), 'q_frac_by_band':[
              float(np.mean(b)) for b in np.array_split((q/total)**2,3)]}
        return out,np.log10(h),np.log10(total)

    states = {'st1_p3':np.asarray(row['best_bounded'])} if archived is not None else {
        'dx1_row40':np.clip(np.asarray(row['best_bounded']),np.asarray(p.bounds[0]),ub)}
    if archived is not None:
        states['template']=np.asarray(archived['start']['design'])
    out={}
    for key,x in states.items():
        native, h, n=score(x)
        def set_mass_upper(mask):
            altered, h2, n2=score(np.where(mask,ub,x))
            assert native['caps']==altered['caps']
            return altered, {
                'delta_loss':altered['loss']-native['loss'],
                'changed_masses':int(np.count_nonzero(mask & (x!=ub))),
                'log_abs_transfer_by_band':[float(b.mean()) for b in np.array_split(h2-h,3)],
                'log_abs_noise_by_band':[float(b.mean()) for b in np.array_split(n2-n,3)]}

        full, change = set_mass_upper(im)
        out[key]={'native':native,'max_mass':full,'heavy_minus_native':change}
        if key != 'template':
            small = im & (x<.1)  # partition also used in the independent c10 check
            _, light_change = set_mass_upper(small)
            _, rest_change = set_mass_upper(im & ~small)
            chosen=np.flatnonzero(small)
            single={pairs[i][0]:set_mass_upper(np.arange(x.size)==i)[1] for i in chosen}
            out[key].update(light_group_only=light_change,other_group_only=rest_change,
                light_group_params=[(pairs[i][0],float(x[i])) for i in chosen],light_single_only=single)
    if archived is not None:
        out['p3_minus_template']={k:out['st1_p3']['native'][k]-out['template']['native'][k] for k in (
            'loss','log_gw','log_detector_q','log_detector_total')}
    return out


if __name__=='__main__':
    p3={r['case']:r for l in ST1.read_text().splitlines() if (r:=json.loads(l))['label']=='p3'}
    dx1=min((json.loads(l) for l in DX1.read_text().splitlines()),key=lambda r:r['best'])
    for c in sys.argv[1:] or ('c9','c2','c10'):
        print(json.dumps({'case':c, 'analysis':measure(c,dx1 if c=='c10' else p3[c])}),flush=True)
