"""Read-only live checks for the exact registered Galvani campaign target."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import shlex
import subprocess

from lab.campaigns.mlcloud_remote_tasks import SSH_OPTIONS
from .deployment import IDENTITY, PYTHON, REMOTE, save
from .preparation import VERSIONS


def capture(output):
    output = Path(output).resolve()
    output.mkdir(parents=True,mode=0o700,exist_ok=False)
    results = {}

    def query(name,arguments):
        command = shlex.join(arguments)
        result = subprocess.run(['ssh','-n',*SSH_OPTIONS,'mlcloud-galvani',command],
            capture_output=True,text=True,timeout=60,check=True)
        (output/(name+'.txt')).write_text(result.stdout)
        results[name] = result.stdout
        return result.stdout

    user = query('identity',['id','-un']).strip()
    work = query('work',['printenv','WORK']).strip()
    configuration = query('configuration',['scontrol','show','config'])
    match = re.search(r'^ClusterName\s*=\s*(\S+)',configuration,re.M)
    if user != IDENTITY['user'] or not match or match[1] != IDENTITY['cluster']:
        raise ValueError('live exact cluster/user differs')
    if not REMOTE.is_relative_to(Path(work)):
        raise ValueError('campaign is outside live durable WORK')
    query('clock',['date','-Iseconds'])
    associations = query('associations',['sacctmgr','show','associations','user='+user,
        'format=Cluster,Account,User,Partition,QOS','--noheader','--parsable2'])
    if not any(row[0] == IDENTITY['cluster'] and row[1] == IDENTITY['account']
        and row[2] == user and 'normal' in row[4].split(',')
        for row in (line.split('|') for line in associations.splitlines()) if len(row)>=5):
        raise ValueError('live account or normal QOS association differs')
    partition = query('partition',['scontrol','show','partition',IDENTITY['partition']])
    if 'State=UP' not in partition or 'MaxTime=3-00:00:00' not in partition:
        raise ValueError('normal partition policy differs')
    node_names = re.search(r'\bNodes=(\S+)',partition)[1]
    nodes = query('nodes',['scontrol','show','node',node_names,'-o'])
    query('fairshare',['sshare','-A',IDENTITY['account'],'-u',user,'-l'])
    query('queue',['squeue','-u',user])
    expression = 'import importlib.metadata,json; print(json.dumps({k:importlib.metadata.version(k) for k in '+repr(list(VERSIONS))+'}))'
    versions = json.loads(query('dependencies',[PYTHON,'-I','-B','-c',expression]))
    if versions != VERSIONS:
        raise ValueError('live frozen runtime dependency versions differ')
    available = 0
    rows = []
    for line in nodes.splitlines():
        fields = dict(token.split('=',1) for token in line.split() if '=' in token)
        def gpu_count(key):
            found = re.search(r'(?:^|,)gres/gpu=(\d+)(?:,|$)',fields.get(key,''))
            return int(found[1]) if found else 0
        free = gpu_count('CfgTRES')-gpu_count('AllocTRES')
        ordinary = fields['State'] in ('MIXED','IDLE')
        cpus = int(fields['CPUTot'])-int(fields['CPUAlloc'])
        memory = int(fields['RealMemory'])-int(fields['AllocMem'])
        if ordinary and cpus>=4 and memory>=32768:
            available += max(0,min(free,cpus//4,memory//32768))
        rows.append(dict(node=fields['NodeName'],state=fields['State'],free_gpus=free,
                         free_cpus=cpus,free_memory_mb=memory))
    row = dict(at=datetime.now(timezone.utc).isoformat(),target=IDENTITY,
        remote_root=str(REMOTE),authority='User authorized FINAL-FOUR launch, scheduling and exact capacity inspection.',
        immediate_lane_slots=available,nodes=rows,dependency_versions=versions,
        submissions=0,limitation='Immediate counts and queue predictions do not guarantee scheduler admission.')
    save(output/'receipt.json',row)
    return row


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',required=True,type=Path)
    print(json.dumps(capture(parser.parse_args().output),indent=2))
