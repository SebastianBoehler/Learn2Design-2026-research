"""One allocation installs the single shared runtime; its peer only reads it."""
import os
import subprocess
import sys
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as save
from lab.public_reference.runner import PACKAGES
from .panel_context import require_job, require_no_failure, wait_for


def require_environment(environment):
    expected = dict(JAX_ENABLE_X64='1',PYTHONHASHSEED='0',
                    JAX_ENABLE_COMPILATION_CACHE='false',PYTHONDONTWRITEBYTECODE='1')
    if any(environment.get(k) != value for k,value in expected.items()):
        raise ValueError('confirmation precision, seed or cache environment differs')


def prepare_runtime(root, lane, source):
    require_no_failure(root)
    require_job(root,source,lane,os.environ.get('SLURM_JOB_ID'))
    venv = root/'venv'
    python = venv/'bin/python'
    ready = dict(source=source,python=str(python),packages=list(PACKAGES))
    if lane == 'a':
        save(root/'runtime-setup.json',dict(source=source,lane=lane))
        if venv.exists() or (root/'runtime-ready.json').exists():
            raise FileExistsError('confirmation runtime already exists; no replacement')
        subprocess.run([sys.executable,'-m','venv',str(venv)],check=True,timeout=60)
        subprocess.run([str(python),'-m','pip','install','--disable-pip-version-check',
                        '--no-input','--only-binary=:all:',*PACKAGES],check=True,timeout=600)
        save(root/'runtime-ready.json',ready)
    else:
        if wait_for(root/'runtime-ready.json',root,900) != ready:
            raise ValueError('shared confirmation runtime readiness identity mismatch')
    if not python.is_file():
        raise ValueError('shared confirmation interpreter missing')
    return python
