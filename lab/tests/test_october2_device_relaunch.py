"""The requested relaunch changes placement, preserving exact science and bounds."""
import json
from pathlib import Path
import subprocess
from types import ModuleType

ROOT=Path(__file__).resolve().parents[2]/'run_data/october2-20261002'


def test_source_bound_relaunch_keeps_packages_assignments_and_allocation_cap():
    old=ROOT/'binding-amendment-two';root=ROOT/'device-relaunch-two'
    path=root/'repo/lab/october2_campaign/deployment.py'
    module=ModuleType('relaunch_test');module.__file__=str(path)
    exec(compile(path.read_bytes(),str(path),'exec'),module.__dict__)
    manifest,plan,specs=module.controls(root)
    parent=json.loads((old/'plan.json').read_text())
    assert plan['packages']==parent['packages']
    assert plan['assignments']==parent['assignments']
    assert plan['lanes']==parent['lanes']
    assert plan['resources']['aggregate_maximum_gpu_seconds']==51900+104040+34<216000
    for kind in specs:
        script=root/module.location(kind)/'control/job.sbatch'
        subprocess.run(['/bin/bash','-n',str(script)],check=True)
        assert ('#SBATCH --exclude=galvani-cn213' in script.read_text())==(kind!='manager')
        if kind in ('SG','NP'):assert '#SBATCH --deadline=2026-10-03T02:00:00' in script.read_text()
    assert specs['SG'].gpus==specs['NP'].gpus==specs['infra'].gpus==1
    assert manifest['source_sha256']==json.loads((root/'authorization.json').read_text())['source_sha256']


def test_infrastructure_and_workers_retain_visibility_before_cuda_boundaries():
    root=ROOT/'device-relaunch-two/repo/lab/october2_campaign'
    infra=(root/'infra.py').read_text();worker=(root/'worker.py').read_text()
    assert infra.index("'infra-smoke/visibility-before-import.json'")<infra.index('runtime = capture(policy)')
    assert worker.index("'visibility-before-import.json'")<worker.index('submission = load_file')
    for source in (infra,worker):
        assert "'galvani-cn213'" in source
        assert "'CUDA_VISIBLE_DEVICES'" in source
        assert 'objective_evaluations=0' in source
