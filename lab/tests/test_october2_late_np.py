"""The later finish applies to NP only and cannot duplicate the running SGR lane."""
import json
from pathlib import Path
import subprocess

from lab.october2_campaign.launch import load

ROOT=Path(__file__).resolve().parents[2]/'run_data/october2-20261002'


def test_late_np_preserves_science_and_excludes_duplicate_running_lanes():
    root=ROOT/'late-np-relaunch';parent=ROOT/'device-relaunch-two'
    m=load(root);source,plan,specs=m.controls(root)
    old=json.loads((parent/'plan.json').read_text())
    assert set(plan['lanes'])=={'NP'} and set(specs)=={'manager','infra','NP'}
    assert plan['packages']==old['packages']
    assert all(v==old['assignments'][k] for k,v in plan['assignments'].items())
    assert plan['resources']['aggregate_maximum_gpu_seconds']==3*51900+240+44<216000
    assert plan['schedule']['allocation_latest_start']=='2026-10-02T12:35:00+02:00'
    assert plan['schedule']['cluster_validation_finish_by']=='2026-10-03T03:00:00+02:00'
    for kind in specs:
        p=root/m.location(kind)/'control/job.sbatch'
        subprocess.run(['/bin/bash','-n',str(p)],check=True)
    assert '#SBATCH --deadline=2026-10-03T03:00:00' in (root/'lanes/NP/control/job.sbatch').read_text()
    assert source['source_sha256']==json.loads((root/'authorization.json').read_text())['source_sha256']


def test_shared_writer_reconstructs_exact_live_source_and_refuses_existing_frozen_output(tmp_path):
    import pytest
    from lab.october2_campaign.freeze import finish,read_frozen
    manifest,members=read_frozen(ROOT/'late-np-relaunch')
    assert finish(tmp_path,members)==manifest['source_sha256']
    with pytest.raises(FileExistsError):finish(tmp_path,members)
