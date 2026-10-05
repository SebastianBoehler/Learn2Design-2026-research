"""Scheduled CPU allocations own exact-ID supervision and validated succession."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import pwd
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from lab.campaigns.slurm_cli import run_and_record_outcome
from lab.campaigns.mlcloud_smoke_run import validate_outcome
from lab.round3_campaign.runtime import check
from lab.final_round_campaign.validation import check_environment
from lab.october3_campaign.contract import epoch,SLOTS,location,read,save,digest
from lab.october3_campaign.controls import controls
from lab.october3_campaign.submit import admit


def settle(root,kind,specs):
    directory=root/location(kind)
    row=run_and_record_outcome(directory/'control/spec.json',directory/'control/job.sbatch',
                               directory/'outcome.json',recover=True)
    if row['status']=='success':
        validate_outcome(row,specs[kind])
    return row


def verified_terminal(root,kind,spec,outcome):
    directory=root/location(kind)
    validate_outcome(outcome,spec)
    if (read(directory/'identity.json')!=spec.identity(outcome['job_id'])
            or read(directory/'terminal.json')!=dict(spec.identity(outcome['job_id']),
                schema='learn2design.slurm-terminal.v1',state='COMPLETED',exit_code='0:0',
                elapsed=outcome['elapsed'],result_sha256=outcome['result_sha256'])
            or digest(spec.result_path if spec.result_path.is_relative_to(root) else
                      directory/('result.json' if kind.endswith('-infra') else 'driver/complete.json'))
                      !=outcome['result_sha256']):
        raise ValueError('exact terminal/result evidence differs: '+kind)


def previous_wave(root,previous,source,specs,deadline,*,wall=time.time,sleep=time.sleep):
    path=root/location(previous+'-manager')/'driver/complete.json'
    while not path.exists():
        if (root/location(previous+'-manager')/'driver/failed.json').exists():
            raise RuntimeError('previous wave failed; future GPU admission denied')
        if wall()>=deadline:
            raise TimeoutError('previous wave cannot validate before own admission cutoff')
        sleep(min(15,max(0,deadline-wall())))
    row=read(path)
    if (row.get('status')!='validated' or row.get('source_sha256')!=source
            or row.get('wave')!=previous or row.get('failed_lanes')!=[]):
        raise ValueError('previous wave scientific closure differs')
    for slot in SLOTS:
        kind=previous+'-'+slot
        outcome=read(root/location(kind)/'outcome.json')
        verified_terminal(root,kind,specs[kind],outcome)
        complete=read(root/location(kind)/'driver/complete.json')
        if complete['status']!='validated' or complete['source_sha256']!=source:
            raise ValueError('previous own scientific result differs')
    return row


def qualify(root,wave,specs,source):
    kind=wave+'-infra'
    directory=root/location(kind)
    outcome=read(directory/'outcome.json')
    verified_terminal(root,kind,specs[kind],outcome)
    result,runtime,metadata,policy=(read(p) for p in (directory/'result.json',
        directory/'runtime.json',directory/'runtime-metadata.json',root/'runtime-policy.json'))
    check(runtime,policy)
    check_environment(root,runtime)
    if (result.get('status')!='success' or result.get('source_sha256')!=source
            or result.get('runtime_sha256')!=digest(directory/'runtime.json')
            or result.get('job_id')!=outcome['job_id'] or runtime['job_id']!=outcome['job_id']
            or metadata['source_sha256']!=source or metadata['packages']!=policy['packages']
            or metadata['runtime_policy_sha256']!=digest(root/'runtime-policy.json')
            or result.get('objective_evaluations')!=0 or metadata['objective_evaluations']!=0):
        raise ValueError('allocated infrastructure proof differs')
    save(directory/'qualification.json',dict(status='validated',source_sha256=source,
        job_id=outcome['job_id'],files={n:digest(directory/n) for n in
          ('result.json','runtime.json','runtime-metadata.json','outcome.json','terminal.json')}))


def execute(root,wave,*,control_loader=controls,submit=admit,observer=settle,
            wall=time.time,sleep=time.sleep,env=None,user=None):
    os.umask(0o077)
    root=Path(root).resolve(strict=True)
    manifest,plan,specs=control_loader(root)
    source=manifest['source_sha256']
    item,kind=plan['waves'][wave],wave+'-manager'
    env=os.environ if env is None else env
    user=pwd.getpwuid(os.getuid()).pw_name if user is None else user
    job=env.get('SLURM_JOB_ID','')
    expected=dict(SLURM_CLUSTER_NAME=plan['target']['cluster'],SLURM_JOB_ACCOUNT=plan['target']['account'],
        SLURM_JOB_PARTITION=plan['target']['partition'],SLURM_NTASKS='1',
        SLURM_CPUS_PER_TASK='1',SLURM_MEM_PER_NODE='4096')
    if (not job.isdigit() or user!=plan['target']['user'] or env.get('SLURM_JOB_GPUS') not in (None,'')
            or any(env.get(k)!=v for k,v in expected.items())
            or read(root/location(kind)/'identity.json')!=specs[kind].identity(job)):
        raise ValueError('own exact CPU-only manager allocation differs')
    state=root/location(kind)/'driver'
    state.mkdir(parents=True,mode=0o700,exist_ok=True)
    if any(state.iterdir()):
        raise FileExistsError('own manager already contains execution evidence')
    save(state/'started.json',dict(source_sha256=source,wave=wave,job_id=job,at=wall()))
    try:
        deadline=min(epoch(r['latest_start']) for r in item['slots'].values())
        if wall()>=deadline:
            raise TimeoutError('own full-wave admission window already closed')
        if item['previous']:
            previous_wave(root,item['previous'],source,specs,deadline,wall=wall,sleep=sleep)
        try:
            submit(root,wave+'-infra',specs)
        except Exception:
            if not (root/location(wave+'-infra')/'attempt.json').exists():
                raise
            # Recovery/settlement supervises an ambiguous exact attempt; never sbatch again.
        infra=observer(root,wave+'-infra',specs)
        if infra['status']!='success':
            raise RuntimeError('own infrastructure failed; science denied')
        qualify(root,wave,specs,source)
        launched,failures=[],{}
        for slot in SLOTS:
            lane=wave+'-'+slot
            try:
                if wall()>=epoch(item['slots'][slot]['latest_start']):
                    raise TimeoutError('own lane admission cutoff passed')
                control_loader(root)
                submit(root,lane,specs)
                launched.append(lane)
            except Exception as error:
                failures[lane]=f'{type(error).__name__}: {error}'
                save(state/(lane+'.dispatch-failed.json'),dict(error=failures[lane],source_sha256=source))
                if (root/location(lane)/'attempt.json').exists():
                    launched.append(lane)
        # A sibling failure never cancels already released healthy lanes.
        with ThreadPoolExecutor(max_workers=4) as pool:
            futures={lane:pool.submit(observer,root,lane,specs) for lane in launched}
            for lane,future in futures.items():
                try:
                    row=future.result()
                    verified_terminal(root,lane,specs[lane],row)
                    result=read(root/location(lane)/'driver/complete.json')
                    if result.get('status')!='validated' or result.get('source_sha256')!=source:
                        raise ValueError('own scientific closure differs')
                    failures.pop(lane,None)
                except Exception as error:
                    failures[lane]=f'{type(error).__name__}: {error}'
        row=dict(status='validated' if not failures else 'failed',wave=wave,source_sha256=source,
            job_id=job,failed_lanes=sorted(failures),errors=failures,objective_evaluations=0,at=wall())
        save(state/'complete.json',row)
        if failures:
            raise RuntimeError('wave incomplete; successor GPU admission denied')
        return row
    except BaseException as error:
        save(state/'failed.json',dict(status='failed',source_sha256=source,
             wave=wave,job_id=job,error=f'{type(error).__name__}: {error}',automatic_replacements=False))
        raise


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--wave',required=True)
    parser.add_argument('--infra',action='store_true')
    args=parser.parse_args()
    if args.infra:
        from lab.october3_campaign.infra import execute as infrastructure
        infrastructure(args.root,args.wave)
    else:
        execute(args.root,args.wave)
