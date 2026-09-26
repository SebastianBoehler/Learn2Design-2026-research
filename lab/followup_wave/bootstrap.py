"""Verify a frozen campaign archive and prepare the submitted source asset."""
import fcntl
import hashlib
import json
from pathlib import Path
import shutil
import zipfile
from lab.probe_allocation.identity import verify, package
from lab.cma_population.protocol import WHEEL, WHEEL_SHA


def prepare(root):
    source = verify(root)
    with (root / 'package.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        marker = root / 'package-ready.json'
        if marker.exists():
            if json.loads(marker.read_text())['source'] != source:
                raise ValueError('package source mismatch')
            return source
        runtime = json.loads((root / 'repo/lab/correlated_proposals/runtime.json').read_text())
        origin = Path(runtime['python']).parents[2] / 'submission213.zip'
        shutil.copyfile(origin, root / 'submission213.zip')
        package(root)
        wheel = root / 'repo' / WHEEL
        if hashlib.sha256(wheel.read_bytes()).hexdigest() != WHEEL_SHA:
            raise ValueError('CMA wheel mismatch')
        with zipfile.ZipFile(wheel) as archive:
            archive.extractall(root / 'dependencies')
        marker.write_text(json.dumps(dict(source=source, wheel_sha256=WHEEL_SHA)))
        return source
