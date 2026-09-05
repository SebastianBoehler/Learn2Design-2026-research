"""Future pinned runtime setup inside its single GPU allocation."""
import argparse
from pathlib import Path
import subprocess
import sys
import traceback
from lab.parallel_identity import require_source
from lab.campaigns.durable_json import write_json_durable as save

PACKAGES = ('jax[cuda13]==0.9.0.1','dfbench[cuda13]==0.3.3','differometor==0.0.5',
            'optax==0.2.8','numpy==2.4.6','h5py==3.16.0')


def run(venv, output, source, control_path):
    require_source(source)
    if venv.exists() or output.exists():
        raise ValueError('full comparison requires fresh paths')
    try:
        subprocess.run([sys.executable,'-m','venv',str(venv)],check=True,timeout=60)
        python=str(venv/'bin/python')
        subprocess.run([python,'-m','pip','install','--disable-pip-version-check',
                        '--no-input','--only-binary=:all:',*PACKAGES],check=True,timeout=600)
        subprocess.run([python,'-m','lab.parallel_run','--output',str(output),
                        '--source',source,'--control-path',str(control_path)],check=True)
    except BaseException:
        if not output.exists():
            save(output,{'status':'failed','source':source,'error':traceback.format_exc()})
        raise


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('venv','output','control-path'):
        p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--source',required=True)
    run(**vars(p.parse_args()))
