"""GPU-free persistent allocation coordinator; every scored arm is a fresh process."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import traceback
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as save
from lab.campaigns.durable_json import write_json_durable
from lab.campaigns.gpu_process_gate import require_gpu_free_processes
from lab.public_reference.identity import require_source
from .analysis import advancement
from .deadline import process_timeout
from .panel_context import create_context, require_job, require_no_failure, wait_for
from .panel_schedule import assignment, require_remaining
from .panel_seal import require_seal
from .panel_setup import prepare_runtime, require_environment


def run_blocks(root, lane, source, bases):
    from .panel_barrier import validated_history, transitions
    from .panel_pair import validate_pair
    peer = 'b' if lane=='a' else 'a'
    for index in range(5):
        require_no_failure(root)
        require_source(source)
        history = validated_history(root,index,source,bases)
        now = datetime.now(timezone.utc)
        require_remaining(index,now,transitions(history,now))
        context = create_context(root,source,lane,index)
        topology, method = assignment(lane,index)
        directory = context.parent
        command = [sys.executable,'-m','lab.public_reference.runner','--source',source,
            '--topology',str(topology),'--method',method,'--age-stage','confirmation',
            '--output',str(directory/'summary.json')]
        subprocess.run(command,cwd=directory,check=True,timeout=process_timeout(16500))
        other = root/'blocks'/str(index)/peer
        wait_for(other/'summary.json',root,process_timeout(900))
        directories = {lane:directory,peer:other}
        result = validate_pair(directories,source,topology,bases[topology])
        save(directory/'paired-validation.json',result)
        if wait_for(other/'paired-validation.json',root,process_timeout(120)) != result:
            raise ValueError('confirmation parents disagree on paired validation')
        write_json_durable(root/lane/'science/progress.json',dict(source=source,completed_blocks=index+1))
    results = validated_history(root,5,source,bases)
    summary = dict(status='success',source=source,rows=results,promotion_authorized=False,
                   confirmation_gate_passed=advancement([row['delta'] for row in results],'confirmation'))
    save(root/lane/'science/summary.json',summary)


def run(root, lane, source):
    bases = require_seal()
    require_environment(os.environ)
    assignment(lane,0)
    require_source(source)
    require_remaining(0,datetime.now(timezone.utc))
    wait_for(root/'jobs.json',root,300)
    require_job(root,source,lane,os.environ.get('SLURM_JOB_ID'))
    if Path(sys.prefix).resolve() != (root/'venv').resolve():
        python = prepare_runtime(root,lane,source)
        subprocess.run([str(python),'-m',__spec__.name,'--root',str(root),'--source',source,
                        '--lane',lane],check=True,timeout=process_timeout(79200))
        return
    save(root/lane/'science/coordinator-process-gate.json',require_gpu_free_processes((os.getpid(),)))
    run_blocks(root,lane,source,bases)


def record_failure(root, lane, source, error):
    row = dict(status='failed',source=source,lane=lane,error=error,promotion_authorized=False)
    for path in (root/'failures'/f'{lane}.json',root/lane/'science/summary.json'):
        try:
            save(path,row)
        except FileExistsError:
            pass  # Parent and child may receive the same deadline signal together.


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--source',required=True)
    parser.add_argument('--lane',choices=('a','b'),required=True)
    args = parser.parse_args()
    def deadline(signum, frame):
        raise TimeoutError('absolute confirmation science deadline terminated the allocation')
    signal.signal(signal.SIGTERM,deadline)
    try:
        run(args.root,args.lane,args.source)
    except BaseException:
        record_failure(args.root,args.lane,args.source,traceback.format_exc())
        raise


if __name__ == '__main__':
    main()
