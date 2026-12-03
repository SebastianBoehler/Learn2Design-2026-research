"""Compare stock-score round trips for the existing charts at exposed templates."""
from contextlib import redirect_stdout
import json
from pathlib import Path
import sys

import jax
import jax.numpy as jnp
import numpy as np
from dfbench.problems import UIFOProblem

from lab.dx1.charts import CHARTS, Chart, prop_of

sys.path.insert(0,str(Path('.journal/day-review-20261011/fused2').resolve()))
from chart import Chart as S2Chart
from s2ft_base import pair_key, sigmoid

DATA = Path('.journal/2026-12-02-deeper-search/overnight/blind')
jax.config.update('jax_enable_x64', True)


def summarize(case):
    row = json.loads((DATA / f'result-{case}.json').read_bytes())
    with redirect_stdout(sys.stderr):
        p = UIFOProblem(size=3, topology_seed=row['seed'])
    pairs = p.optimization_pairs
    lb, ub = np.asarray(p.bounds)
    x = np.asarray(row['start']['design'])
    props = np.asarray([prop_of(q) for q in pairs])
    at_bound = (x == lb) | (x == ub)
    intentionally_off = (props == 'power') & (x == 0)
    bench = jax.jit(p.objective_function_aux)

    def measure(v):
        _, aux = bench(jnp.asarray(v))
        caps = {k:float(w.max()) for k,w in aux['power_values'].items()}
        return {'loss':float(aux['sensitivity_loss']), 'feasible':bool(aux['is_feasible']),
                'caps':caps, 'max_off_laser_power':float(v[intentionally_off].max(initial=0)),
                'changed_exact_bounds':int(np.count_nonzero(at_bound & (v!=x))),
                'bound_counts_by_kind':{k:int(np.count_nonzero(at_bound & (v!=x) & (props==k)))
                                        for k in sorted(set(props))}}

    states={'original':measure(x)}
    for key in CHARTS:
        chart = Chart(key,pairs,lb,ub)
        rt = chart.to_x(chart.from_x(x))
        states[key] = measure(rt)
        states[key+'_hold_exact_bounds'] = measure(np.where(at_bound,x,rt))
    for key in ('s2ftc','mirrors'):
        chart = S2Chart([pair_key(q) for q in pairs],lb,ub,index=key)
        rt = lb + (ub-lb)*sigmoid(chart.to_z(chart.from_x(x)))
        states[key] = measure(rt)
        states[key+'_hold_exact_bounds'] = measure(np.where(at_bound,x,rt))
    return {'case':case,'bounds_count':int(at_bound.sum()), 'states':states}


if __name__ == '__main__':
    for case in sys.argv[1:] or ('c9','c2'):
        print(json.dumps(summarize(case)),flush=True)
