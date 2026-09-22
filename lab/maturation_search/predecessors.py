"""Read-only exact identity gate for the two immutable predecessor science jobs."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shlex
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.slurm_spec import SlurmJobSpec
from lab.reset_age.transport import ssh
from .protocol import ROOT, PREDECESSOR_JOBS, PREDECESSOR_LANES, PREDECESSOR_SOURCE


def local_identities():
    receipt = json.loads((ROOT/'run_data/landscape-search/deployment.json').read_text())
    expected_local = ROOT/'run_data/landscape-search'/('prepared-'+PREDECESSOR_SOURCE[:12])
    if (receipt['source'] != PREDECESSOR_SOURCE
            or Path(receipt['local_root']).resolve() != expected_local.resolve()
            or any(receipt['jobs'].get(lane) != job for lane, job in zip(PREDECESSOR_LANES, PREDECESSOR_JOBS))):
        raise ValueError('predecessor receipt differs')
    remote = Path(receipt['remote_root'])
    prefix = Path('/mnt/lustre/work/gehler/gfh527/learn2design')
    if remote.parent != prefix or remote.name != receipt['name'] or '..' in remote.parts:
        raise ValueError('predecessor remote root differs')
    identities = {}
    for index, (lane, job) in enumerate(zip(PREDECESSOR_LANES, PREDECESSOR_JOBS)):
        directory = expected_local/lane
        identity = json.loads((directory/'identity.json').read_text())
        spec = SlurmJobSpec.from_dict(json.loads((directory/'control/spec.json').read_text()))
        script = (directory/'control/job.sbatch').read_bytes()
        expected = dict(job_id=job, source_sha256=PREDECESSOR_SOURCE,
            experiment='LANDSCAPE-SEARCH-002', cluster='galvani', user='gfh527',
            account='gehler', partition='a100-galvani', qos='normal',
            result_path=str(remote/lane/'result.json'))
        if any(identity.get(key) != value for key, value in expected.items()):
            raise ValueError('predecessor local identity differs')
        if hashlib.sha256(script).hexdigest() != identity['script_sha256']:
            raise ValueError('predecessor local script differs')
        for key, value in identity.items():
            if hasattr(spec, key) and str(getattr(spec, key)) != str(value):
                raise ValueError('predecessor local specification differs: '+key)
        identities[index] = identity
    return receipt, identities


def checked_readback(value, expected):
    lines = [line.split('|') for line in value['accounting'].splitlines() if line.strip()]
    if len(lines) != 2 or {line[0] for line in lines} != set(PREDECESSOR_JOBS):
        raise ValueError('predecessor accounting missing or ambiguous')
    rows = {line[0]: line for line in lines}
    if set(value['records']) != set(PREDECESSOR_LANES):
        raise ValueError('predecessor remote inventory differs')
    for index, (lane, job) in enumerate(zip(PREDECESSOR_LANES, PREDECESSOR_JOBS)):
        record, identity, row = value['records'][lane], expected[index], rows[job]
        if record['identity'] != identity or record['script_sha256'] != identity['script_sha256']:
            raise ValueError('predecessor remote identity or script differs')
        if len(row) < 9 or row[:5] != [job]+[identity[k] for k in ('cluster', 'user', 'account', 'job_name')]:
            raise ValueError('predecessor accounting owner differs')
        if row[5] not in ('PENDING', 'RUNNING', 'COMPLETING', 'COMPLETED') or row[6] != '0:0':
            raise ValueError('predecessor not pending, active or successfully complete')
        if row[5] != 'PENDING':
            tres = dict(item.split('=', 1) for item in row[8].split(',') if '=' in item)
            if tres.get('gres/gpu') != '1':
                raise ValueError('predecessor GPU allocation differs')
        elif int(row[7]) != 0:
            raise ValueError('pending predecessor already elapsed')
    return expected


def verify(local):
    receipt, identities = local_identities()
    code = '''import json,hashlib,subprocess
from pathlib import Path
r=Path(ROOT);records={}
for lane in LANES:
 p=r/lane
 records[lane]=dict(identity=json.loads((p/'identity.json').read_text()),
   script_sha256=hashlib.sha256((p/'control/job.sbatch').read_bytes()).hexdigest())
raw=subprocess.check_output(['sacct','-X','-j',','.join(JOBS),'-n','-P','-o',
 'JobID,Cluster,User,Account,JobName%90,State,ExitCode,ElapsedRaw,AllocTRES'],text=True)
print(json.dumps(dict(records=records,accounting=raw)))
'''.replace('ROOT', repr(receipt['remote_root'])).replace('LANES', repr(PREDECESSOR_LANES)).replace('JOBS', repr(PREDECESSOR_JOBS))
    value = json.loads(ssh('python3 -c '+shlex.quote(code)))
    value['observed_at'] = datetime.now(timezone.utc).isoformat()
    value['remote_root'] = receipt['remote_root']
    stamp = datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S-%f')
    frozen(local/f'predecessor-readback-{stamp}.json', value)
    return checked_readback(value, identities)
