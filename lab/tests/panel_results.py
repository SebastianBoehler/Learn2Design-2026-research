"""Synthetic endpoint boundary data, never used as scientific evidence."""
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
import numpy as np
from lab.public_reference.analysis import validate
from lab.public_reference.identity import ASSETS
from lab.public_reference.screen_audit import retain
from lab.reset_age.patch import fork_identity
from lab.reset_age.state import CorrectionAge
from lab.reset_age.observations import verify_screen
from lab.tests.panel_fixtures import probes


def endpoints(root, index=0):
    from lab.reset_age.panel_context import create_context
    from lab.reset_age.panel_barrier import coordinate
    from lab.reset_age.panel_schedule import assignment
    if not (root/'jobs.json').exists():
        (root/'jobs.json').write_text(json.dumps(dict(source='a'*64,jobs={'a':'101','b':'102'})))
    contexts = {}
    for lane in ('a','b'):
        path = root/'blocks'/str(index)/lane/'confirmation-context.json'
        contexts[lane] = path if path.exists() else create_context(root,'a'*64,lane,index)
    directories = {lane:path.parent for lane,path in contexts.items()}
    start = (datetime.fromisoformat('2026-09-10T09:45:00+02:00')+timedelta(seconds=index*15000)).isoformat()
    for lane,probe in zip(directories,probes()):
        topology, method = assignment(lane,index)
        corrected = method == 'rank4_reset_age'
        probe['topology'] = topology
        probe['identity'].update(topology_seed=topology,optimizer_seed=93101+index,proposal_seed=93201+index)
        directory = directories[lane]
        (directory/'raw').mkdir(parents=True)
        path = directory/'raw'/f'{method}-result.json'
        age = CorrectionAge(16,corrected)
        for step in range(1,451):
            age.advance(step)
            age.observe(np.ones((16,2)),np.ones((16,2)),np.ones(16),np.ones(16,bool),step/450,step)
            if step in (100,220,330):
                age.clear('kick' if step==100 else 'selection',list(range(16)),step,
                          {100:.32,220:.5,330:.8}[step])
        audit = dict(screens=[retain(path.with_suffix('.screen.npz'),dict(
            candidates=np.ones((1024,2)),merits=np.ones(1024),losses=np.ones(1024),
            feasible=np.ones(1024,bool)))],selected_starts=retain(
                path.with_suffix('.starts.npz'),{'candidates':np.ones((16,2))}))
        loss = .4 if corrected else .43
        fork = fork_identity(ASSETS/'rank4_compatible.py',corrected)
        row = dict(status='success',source=probe['source'],identity=probe['identity'],
            runtime=probe['runtime'],topology=topology,method=method,
            parent_gate={'gpu_context_absent':True},trace=[dict(seconds=14400,losses=[loss],feasible=[True])],
            scored_seconds=14400,wall_seconds=14410,eval_count=1,entry_eval_count=0,
            phase_log=['donor dist=0'],screen_audit=audit,algorithm_source=fork,
            age_stage='confirmation',nominal_seconds=14400,stop_seconds=14400,
            numerical_probe=probe['numerical_probe'],correction_age=age.report(),
            scoring_started_at=start)
        audit['validation'] = verify_screen(row,path,fork['original_sha256'])
        result = validate(row,probe,probe['source'],age_stage='confirmation')
        for filename,value in [('runtime_probe.json',probe),
            ('summary.json',dict(status='success',source=probe['source'],rows=[result],failures=[])),
            (str(path.relative_to(directory)),row)]:
            (directory/filename).write_text(json.dumps(value))
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = {lane:pool.submit(coordinate,contexts[lane],'a'*64,*assignment(lane,index),
            json.loads((root/'jobs.json').read_text())['jobs'][lane],{t:'b'*64 for t in range(1000001,1000006)},start)
            for lane in ('a','b')}
        for lane,future in futures.items():
            _, method = assignment(lane,index)
            path = directories[lane]/'raw'/f'{method}-result.json'
            row = json.loads(path.read_text())
            row['panel_coordination'] = future.result(timeout=5)
            path.write_text(json.dumps(row))
    return directories
