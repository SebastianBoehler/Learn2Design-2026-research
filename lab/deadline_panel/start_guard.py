"""Register the sole execution-only amendment to frozen science batch scripts."""
import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path

from lab.campaigns.durable_artifacts import write_bytes_durable_no_clobber, write_json_durable_no_clobber

LATEST = datetime.fromisoformat('2026-09-29T10:30:00+02:00')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def amended(script, spec):
    marker = '\nexec '
    if script.count(marker) != 1:
        raise ValueError('expected exactly one terminal allocation command')
    guard = """
/usr/bin/python3 - <<'DEADLINE_START_GUARD'
from datetime import datetime, timezone
import os
from pathlib import Path
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber
now = datetime.now(timezone.utc)
if now >= datetime.fromisoformat('2026-09-29T08:30:00+00:00'):
    write_json_durable_no_clobber(Path('process.json'), {
        'status': 'failed', 'job_id': os.environ['SLURM_JOB_ID'],
        'source_sha256': SOURCE_VALUE, 'exit_code': 78,
        'timed_out': False, 'files': {}, 'ended_at': now.isoformat(),
        'error': 'latest authorized science allocation start has passed'})
    raise SystemExit(78)
DEADLINE_START_GUARD
""".replace('SOURCE_VALUE', repr(spec['source_sha256']))
    return script.replace(marker, guard + marker)


def expected(prepared, key):
    original = prepared / key
    spec = json.loads((original / 'spec.json').read_text())
    if digest(original / 'job.sbatch') != spec['script_sha256']:
        raise ValueError('original script identity differs')
    script = amended((original / 'job.sbatch').read_text(), spec).encode()
    registration = dict(original_spec_sha256=digest(original / 'spec.json'),
                        original_script_sha256=spec['script_sha256'],
                        source_sha256=spec['source_sha256'], latest_start=LATEST.isoformat())
    spec = dict(spec, script_sha256=hashlib.sha256(script).hexdigest())
    return spec, script, registration


def validate(prepared, key):
    directory = prepared / 'execution/controls' / key
    spec, script, registration = expected(prepared, key)
    if (json.loads((directory / 'spec.json').read_text()) != spec
            or (directory / 'job.sbatch').read_bytes() != script
            or json.loads((directory / 'registration.json').read_text()) != registration):
        raise ValueError('execution control differs from the sole registered start guard')
    return directory


def prepare(prepared, key):
    if not key.startswith('arm-') or not key[4:].isdigit() or not 0 <= int(key[4:]) < 15:
        raise ValueError('start guards apply only to the fifteen declared science arms')
    directory = prepared / 'execution/controls' / key
    if directory.exists():
        return validate(prepared, key)
    spec, script, registration = expected(prepared, key)
    write_bytes_durable_no_clobber(directory / 'job.sbatch', script)
    write_json_durable_no_clobber(directory / 'spec.json', spec)
    write_json_durable_no_clobber(directory / 'registration.json', registration)
    return validate(prepared, key)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepared', type=Path, required=True)
    parser.add_argument('--key', required=True)
    args = parser.parse_args()
    print(prepare(args.prepared.resolve(), args.key))
