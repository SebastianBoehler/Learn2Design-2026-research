"""Sensitivity of native GS1 and seament checkpoint conclusions to clock and censoring."""
import csv
import itertools
import json
from pathlib import Path
import re
from statistics import mean

import numpy as np

D=Path('.journal/day-review-20261011/fused2/data')
R=D/'gs1-20261128/raw/galvani-g-gs1g'


def boot(values):
    n=len(values)
    x=np.asarray(values)
    sims=x[np.random.default_rng(42).integers(n,size=(10000,n))].mean(axis=1)
    return {'mean':float(x.mean()),'ci':np.quantile(sims,[.025,.975]).tolist(),
            'deeper':int((x<0).sum()),'n':n}


def gs1():
    checkpoints=(1200,3600,14400)
    runs={}
    for arm in ('ctl','global40','anneal40'):
        out={}
        for c in range(1,11):
            name=f'{arm}-r4-c{c}'
            r=json.loads((R/name/'result.json').read_bytes())
            m=re.search(r'warmup done:.*? compiled in ([0-9.]+)s',(R/f'{name}.err').read_text())
            compile_time=float(m[1])
            clock=r['wall_seconds']-14400
            assert 0<compile_time<=clock and r['status']=='success'
            curve=r['curve']
            assert all(a[0]<=b[0] and a[1]>=b[1] for a,b in itertools.pairwise(curve))
            out[c]={'id':(r['topology_seed'],r['optimizer_seed']),'first_compile_clock':curve[0][0]+compile_time,
                    'scores':{kind:{h:min((v for t,v in curve if t+offset<=h),default=None) for h in checkpoints}
                              for kind,offset in [('objective',0),('compile_only',compile_time),('approx_wall',clock)]}}
        runs[arm]=out
    summary={}
    for arm,results in runs.items():
        summary[arm]={'first_compile_clock':[min(v['first_compile_clock'] for v in results.values()),
                                             max(v['first_compile_clock'] for v in results.values())]}
        for h in checkpoints:
            summary[arm][h]={}
            for k in ('objective','compile_only','approx_wall'):
                d=[]
                for c,run in results.items():
                    ctl=runs['ctl'][c]
                    assert run['id']==ctl['id']
                    a,b=run['scores'][k][h],ctl['scores'][k][h]
                    if a is not None and b is not None:
                        d.append(a-b)
                summary[arm][h][k]=boot(d) if d else None
    return summary


def seament(path):
    with path.open(newline='') as f:
        rows=[r for r in csv.DictReader(f) if r['participant_id']=='seament']
    out=[]
    for run in sorted({int(r['run_number']) for r in rows}):
        by_h={int(r['elapsed_minutes']):r for r in rows if int(r['run_number'])==run}
        reading={h:float(r['best_feasible_loss']) for h,r in by_h.items()}
        # Later exact best feasible values lower-bound the earlier true score.
        lo=max(reading[h] for h in reading if h>=20 and by_h[h]['is_exact']=='True')
        # Earlier exact or conservative upper bound still upper-bounds best feasible at 20min.
        hi=min(reading[h] for h in reading if h<=20)
        assert lo<=hi
        out.append((lo,hi))
    return {'n':len(out), '20_min_mean_logical_bounds':[mean(z[i] for z in out) for i in [0,1]],
            'case_bounds':out}


if __name__=='__main__':
    print(json.dumps({'gs1':gs1(), 'official':seament(D/'official-round4/checkpoints.csv'),
                      'public50':seament(Path(__file__).with_name('public-top50-checkpoints.csv'))},indent=2))
