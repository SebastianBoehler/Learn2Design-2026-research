"""Run retained Python validators with all transitive imports from a verified archive."""
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile


def run(archive, manifest, archive_sha256, code, args=(), *, timeout=120):
    archive = Path(archive)
    if hashlib.sha256(archive.read_bytes()).hexdigest() != archive_sha256:
        raise ValueError('retained source archive hash mismatch')
    with tempfile.TemporaryDirectory(prefix='learn2design-frozen-') as directory:
        root = Path(directory)
        with tarfile.open(archive) as tar:
            members = tar.getmembers()
            names = [m.name for m in members]
            if len(names) != len(set(names)) or set(names) != set(manifest):
                raise ValueError('source member inventory mismatch')
            if any(not m.isfile() or Path(m.name).is_absolute() or '..' in Path(m.name).parts
                   for m in members):
                raise ValueError('unsafe source member')
            tar.extractall(root, filter='data')
        for name, expected in manifest.items():
            if hashlib.sha256((root/name).read_bytes()).hexdigest() != expected:
                raise ValueError('source member hash mismatch: '+name)
        if not (root/'lab/__init__.py').is_file():
            raise ValueError('snapshot must own the complete lab package namespace')
        environment = {**os.environ, 'PYTHONPATH':str(root), 'PYTHONNOUSERSITE':'1'}
        return subprocess.run([sys.executable,'-c',code,*map(str,args)],cwd=root,
                              env=environment,text=True,capture_output=True,
                              timeout=timeout,check=True)
