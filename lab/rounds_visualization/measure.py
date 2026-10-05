"""Run frozen submitted policies on a measured two-coordinate restriction."""
import hashlib
import json
from pathlib import Path
import time
from types import ModuleType
import zipfile

import jax.numpy as jnp
import numpy as np

from lab.reset_age.mixed import source_text as mixed_text
from lab.reset_age.patch import source_text as native_text
from lab.telemetry.native import record_native
from lab.telemetry.replay import read_trajectory
from lab.telemetry.trajectory import TrajectoryRecorder
from lab.probe_allocation.variants import load
from .pilot import OUT, ROOT, make_objective


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stage(manifest):
    manifest = json.loads((ROOT/manifest).read_text())
    archive = ROOT/manifest['zip_path']
    if sha(archive) != manifest['zip_sha256']:
        raise ValueError('submitted archive identity differs')
    target = OUT/f"submission-{manifest['codabench_submission_id']}"
    target.mkdir(exist_ok=True)
    with zipfile.ZipFile(archive) as z:
        for name in z.namelist():
            if name.startswith('assets/') or name == 'submission.py':
                path = target/name
                path.parent.mkdir(exist_ok=True)
                path.write_bytes(z.read(name))
    return target, manifest


def grid(indices):
    if (OUT/'surface.json').exists():
        raise FileExistsError('retained surface already exists; use a fresh output directory')
    obj, meta = make_objective(1800, indices)
    obj.warmup_vmap_value_aux(batch_size=8)
    obj.start_logging()
    # Include the reproduced donor coordinate, not only a uniform coarse raster.
    axes = [np.unique(np.r_[np.linspace(float(obj.bounds[0,i])+1e-6,
        float(obj.bounds[1,i])-1e-6,12), float(obj.fixed[indices[i]])]) for i in range(2)]
    xx, yy = np.meshgrid(*axes)
    points = np.column_stack((xx.ravel(), yy.ravel()))
    rows = []
    for start in range(0,len(points),8):
        loss, aux = obj.vmap_value_aux(jnp.asarray(points[start:start+8]))
        for p,l,f in zip(points[start:start+8],np.asarray(loss),np.asarray(aux['is_feasible'])):
            rows.append(dict(x=float(p[0]),y=float(p[1]),
                loss=float(l) if np.isfinite(l) else None,feasible=bool(f)))
        print(f'grid {min(start+8,len(points))}/{len(points)}',flush=True)
    result = dict(donor=meta,indices=indices,pairs=[list(p) for p in obj.optimization_pairs],
        axes=[a.tolist() for a in axes],points=rows,seconds=float(obj.time_elapsed),
        scope='measured slice; two reflectivities free; remaining 192 settings fixed')
    (OUT/'surface.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    return result


def round_one(obj, folder, manifest):
    source = (folder/'submission.py').read_text()
    extra = ('            self._recorder.reset(objective, [0], '
             '"archive_reanchor" if best_params is not None else "memory_reset")\n')
    anchor = '                    state = transform.init(params)\n'
    if source.count(anchor) != 1:
        raise ValueError('round one reset source anchor differs')
    changed = source.replace(anchor, anchor+extra.replace('            ', '                    ',1))
    changed = changed.replace('        objective.start_logging()',
        '        objective.start_logging()\n        self._recorder.begin(objective)')
    anchor = '            loss, grads, aux = objective.value_and_grad_aux(params)'
    changed = changed.replace(anchor,'            before = objective.eval_count\n'+anchor+
        '\n            self._recorder.evaluated(objective, before, params[None,:], '
        'jnp.asarray([loss]), jnp.asarray([aux["is_feasible"]]), jnp.asarray([aux["penalty"]]))')
    module = ModuleType('recorded_round_one')
    exec(compile(changed,str(folder/'submission.py'), 'exec'),module.__dict__)
    algorithm = module.MyAlgorithm()
    recorder = TrajectoryRecorder(OUT/'round1.jsonl',dict(source_sha256=manifest['source_sha256'],
        fork_sha256=hashlib.sha256(source.encode()).hexdigest(),
        instrumented_sha256=hashlib.sha256(changed.encode()).hexdigest()))
    algorithm._recorder = recorder
    status = 'failed'
    try:
        algorithm.optimize(obj,random_seed=31003)
        status = 'complete'
    finally:
        recorder.close(obj,status)


def run_round(number, manifest_path, method, indices):
    if any((OUT/f'round{number}.{suffix}').exists() for suffix in ('json','jsonl')):
        raise FileExistsError('retained round already exists; use a fresh output directory')
    folder,manifest = stage(manifest_path)
    obj,_ = make_objective(180,indices)
    started=time.perf_counter()
    print(f'round {number} starts: 180 scored seconds; two free coordinates',flush=True)
    if number == 1:
        round_one(obj,folder,manifest)
        phases=[]
    else:
        asset=folder/'assets/rank4_compatible.py'
        algorithm=load(asset,method)
        # CPU teaching restriction: retain all sixteen donor-initialized chains,
        # omit the expensive expanded screen, and retain the recorded failed screen.
        algorithm.inner.screen_pool=16
        source=(mixed_text if method=='S' else lambda s:native_text(s,False))(asset.read_text())
        with record_native(algorithm,obj,source,OUT/f'round{number}.jsonl',
            dict(source_sha256=manifest['source_sha256'],optimizer_seed=31003)):
            algorithm.optimize(obj,random_seed=31003)
        phases=algorithm.phase_log
    replay=read_trajectory((OUT/f'round{number}.jsonl').read_bytes())
    result=dict(round=number,submission=manifest['codabench_submission_id'],
        zip_sha256=manifest['zip_sha256'],source_sha256=manifest['source_sha256'],
        wall_seconds=time.perf_counter()-started,scored_seconds=float(obj.time_elapsed),
        phases=phases,identity=replay['identity'],frames=replay['frames'],events=replay['events'],
        terminal=replay['terminal'],scope='short run of submitted policy on two-coordinate restriction')
    result['preview_changes']=dict(free_coordinates=indices,scored_seconds=180,
                                  expanded_screen=False if number>1 else None,
                                  initial_chains=1 if number==1 else 16,
                                  batch_ceiling=8)
    (OUT/f'round{number}.json').write_text(json.dumps(result,allow_nan=False)+'\n')
    print(f'round {number}: {len(replay["frames"])} recorded batches',flush=True)


def main():
    if any((OUT/name).exists() for name in ('surface.json','round1.jsonl','round2.jsonl','round3.jsonl')):
        raise FileExistsError('retained experiment already exists; use a fresh output directory')
    pilot=json.loads((OUT/'pilot.json').read_text())
    indices=pilot['indices']
    grid(indices)
    for number,path,method in [(1,'submissions/history/submission-48.json',None),
                              (2,'submissions/history/submission-213.json','S'),
                              (3,'submissions/current/manifest.json','N')]:
        run_round(number,path,method,indices)


if __name__ == '__main__':
    main()
