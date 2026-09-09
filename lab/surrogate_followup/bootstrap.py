"""One allocation: bounded dependency setup, immutable probe, bounded training."""
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time
import traceback
from lab.campaigns.durable_json import write_json_durable as save
from lab.campaigns.mlcloud_smoke_payload import run_smoke

PACKAGES = ('jax[cuda13]==0.9.0.1','optax==0.2.8','numpy==2.4.6','scipy==1.17.1')


def main(root, installed=False):
    deployment = json.loads((root/'deployment.json').read_text())
    manifest = json.loads((root/'source-manifest.json').read_text())
    source = hashlib.sha256(json.dumps(manifest,sort_keys=True).encode()).hexdigest()
    assert source == deployment['source']
    for name, expected in manifest.items():
        assert hashlib.sha256((root/'repo'/name).read_bytes()).hexdigest() == expected
    data = json.loads((root/'input/manifest.json').read_text())
    assert hashlib.sha256((root/'input/data.npz').read_bytes()).hexdigest() == data['data_sha256']
    assert hashlib.sha256((root/'input/manifest.json').read_bytes()).hexdigest() == deployment['input_manifest_sha256']
    if not installed:
        start = time.monotonic()
        try:
            subprocess.run([sys.executable,'-m','venv',str(root/'venv')],check=True,timeout=60)
            python = str(root/'venv/bin/python')
            subprocess.run([python,'-m','pip','install','--only-binary=:all:',
                '--no-input','--disable-pip-version-check',*PACKAGES],check=True,timeout=480)
            save(root/'science/setup.json',dict(seconds=time.monotonic()-start,packages=PACKAGES))
            subprocess.run([python,'-m','lab.surrogate_followup.bootstrap',str(root),'installed'],
                           check=True,timeout=720)
        except BaseException:
            save(root/'science/failure.json',dict(status='failed',error=traceback.format_exc(),source=source))
            raise
        return
    import jax
    devices = jax.devices()
    assert len(devices)==1 and devices[0].platform=='gpu'
    probe = run_smoke(root/'science/hardware.json',task_id=deployment['name'],experiment='EXP-100')
    assert probe['gpu']['name']=='NVIDIA A100-PCIE-40GB'
    save(root/'science/runtime.json',dict(source=source,input=data['data_sha256'],
        job_id=os.environ['SLURM_JOB_ID'],platform=platform.platform(),python=sys.version,
        jax=jax.__version__,devices=[str(d) for d in devices],topology_seed=None,
        optimizer_seeds=[100001,100002,100003],objective_evaluations=0,
        packages={d.metadata['Name']:d.version for d in importlib.metadata.distributions()},
        deterministic_settings={k:os.environ.get(k) for k in
            ['PYTHONHASHSEED','JAX_ENABLE_X64','XLA_PYTHON_CLIENT_PREALLOCATE','CUDA_VISIBLE_DEVICES']}))
    from .train import run
    run(root)

if __name__ == '__main__': main(Path(sys.argv[1]),len(sys.argv)>2)
