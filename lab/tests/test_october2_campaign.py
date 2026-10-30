"""Exercise frozen producer/driver seams, complete horizons and approval boundary."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

import pytest

from lab.october2_campaign.specialize import sources

ROOT = Path(__file__).resolve().parents[2]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize('count',[3,4])
def test_frozen_producer_and_new_driver_sequence(count,tmp_path,monkeypatch):
    folder=ROOT/f'run_data/october2-20261002/frozen-{("three" if count==3 else "four")}-v4'
    if not (folder/'packages').exists(): pytest.skip('needs untracked raw data: '+str(folder))
    if not folder.exists():
        pytest.fail('prepare both actual frozen proposals before seam test')
    deployment=load('oct2_deployment_'+str(count),folder/'repo/lab/october2_campaign/deployment.py')
    plan=json.loads((folder/'plan.json').read_text())
    deployment.validate_plan(plan)
    manifest=deployment.verify_source(folder)
    approved=json.loads((folder/'authorization.json').read_text())['authorized']
    if approved:
        checked,_,specs=deployment.controls(folder)
        assert checked==manifest and set(specs)==set(deployment.KINDS)
    else:
        with pytest.raises(ValueError,match='authorization missing'):
            deployment.controls(folder)
    validation=load('oct2_validation_'+str(count),folder/'repo/lab/october2_campaign/validation.py')
    monkeypatch.setitem(sys.modules,'lab.october2_campaign.validation',validation)
    driver=load('oct2_driver_'+str(count),folder/'repo/lab/october2_campaign/driver.py')
    for lane in plan['lanes']:
        rows=driver.assignments(folder,lane,plan,manifest)
        assert len([r for r in rows if not r['qualification']])==3
        assert sum(r['participant_runtime_cap_seconds']+r['validation_runtime_cap_seconds'] for r in rows)==plan['lanes'][lane]['allocation_seconds']
        assert all(r['stop_seconds']==14400 for r in rows if not r['qualification'])
    assert plan['resources']['max_allocated_gpu_seconds']==sum(r['allocation_seconds'] for r in plan['lanes'].values())+240
    assert deployment.draft('manager',manifest['source_sha256'],plan).time_limit=='17:00:00'
    if count==4:
        assert deployment.draft('R2',manifest['source_sha256'],plan).time_limit=='15:15:00'


def test_specialization_contains_all_new_dependencies():
    members=sources(('N','SG','NP'),'fixed-root')
    for name,data in members.items():
        compile(data,name,'exec')
    validation=members['repo/lab/october2_campaign/validation.py'].decode()
    assert 'NP qualification executed sparse work' in validation
    assert "lab/october2_campaign" in members['repo/lab/october2_campaign/driver.py'].decode()


@pytest.mark.parametrize('method',['N','SG','NP'])
def test_real_package_entry_fork_and_dependency_closure(method,tmp_path):
    folder=ROOT/'run_data/october2-20261002/frozen-three-v4'
    package=folder/f'packages/{method}.zip'
    if not package.exists(): pytest.skip('needs untracked raw data: '+str(package))
    # Run the actual package in a fresh process: inherited lab modules must not leak.
    script='''
import importlib.util,json,pathlib,sys,zipfile
root=pathlib.Path(sys.argv[1]); package=pathlib.Path(sys.argv[2])
with zipfile.ZipFile(package) as z:z.extractall(root)
sys.path.insert(0,str(root))
spec=importlib.util.spec_from_file_location('submission',root/'submission.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
a=m.MyAlgorithm(); identity=json.loads((root/'SCIENTIFIC_IDENTITY.json').read_text())
assert a.algorithm.module.source_fork['fork_sha256']==identity['algorithm_fork_sha256']
for name,module in sys.modules.items():
 if name=='lab' or name.startswith('lab.'):
  assert pathlib.Path(module.__file__).resolve().is_relative_to(root)
print(identity['method'])
'''
    completed=subprocess.run([sys.executable,'-I','-c',script,str(tmp_path),str(package)],capture_output=True,text=True,timeout=60)
    assert completed.returncode==0,completed.stderr
    assert completed.stdout.strip().splitlines()[-1]==method
