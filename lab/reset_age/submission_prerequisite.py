"""Exact EXP109 full lifecycle/science validator captured for EXP112 admission."""
CODE = '''import sys,json,hashlib
from pathlib import Path
from lab.public_reference.identity import require_source,ASSETS
from lab.public_reference.analysis import validate
from lab.reset_age.protocol import Contract
from lab.reset_age.observations import verify_screen,compare_pair
from lab.campaigns.slurm_spec import SlurmJobSpec
from lab.campaigns.mlcloud_smoke_run import validate_outcome
from lab.campaigns.runtime_provenance import validate_runtime_provenance
p=Path(sys.argv[1]);d=json.loads(sys.argv[2]);source=d['source'];require_source(source)
read=lambda q:json.loads(q.read_text())
sha=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
hashes=read(p/'hashes.json')
assert set(hashes)=={q.relative_to(p).as_posix() for q in p.rglob('*') if q.is_file() and q.name not in ('hashes.json','accounting.json')}
for name,digest in hashes.items():assert sha(p/name)==digest,name
accounting=read(p/'accounting.json')
assert len(accounting)==2
rules=Contract('mixed-development');topology=d['topology'];lifecycle={}
for record_index,kind in enumerate(('smoke','science')):
 identity=read(p/kind/'identity.json');spec=SlurmJobSpec.from_dict(read(p/kind/'control/spec.json'))
 terminal=read(p/kind/'terminal.json');outcome=read(p/kind/'outcome.json')
 assert identity['job_id']==d[kind+'_job_id']
 assert all(identity[k]==v for k,v in dict(cluster='galvani',user='gfh527',account='gehler',partition='a100-galvani',qos='normal',gpus=1,source_sha256=source).items())
 assert all(terminal[k]==v for k,v in identity.items() if k!='schema')
 assert all(spec.as_dict()[k]==v for k,v in identity.items() if k in spec.as_dict())
 assert sha(p/kind/'control/job.sbatch')==identity['script_sha256']
 assert terminal['state']=='COMPLETED' and terminal['exit_code']=='0:0'
 entries=[line.split('|') for line in accounting[record_index].splitlines() if line.split('|')[0]==identity['job_id']]
 assert len(entries)==1 and entries[0][1:5]==['gfh527','gehler','COMPLETED','0:0']
 elapsed=terminal['elapsed'].split('-');clock=list(map(int,elapsed[-1].split(':')))
 assert len(clock)==3
 assert int(entries[0][5])==(int(elapsed[0])*86400 if len(elapsed)==2 else 0)+clock[0]*3600+clock[1]*60+clock[2]
 validate_outcome(outcome,spec)
 assert outcome['job_id']==identity['job_id']
 result=p/kind/('summary.json' if kind=='science' else 'result.json')
 assert sha(result)==terminal['result_sha256']==outcome['result_sha256']
 observer=read(p/'observer'/identity['task_id']/'state.json')
 assert observer['task_id']==identity['task_id'] and observer['status']=='success' and observer['exit_code']==0 and observer['error'] is None
 for suffix in ('out','err'):assert (p/kind/'logs'/f'{identity["job_id"]}.{suffix}').is_file()
 lifecycle[kind]=dict(job_id=identity['job_id'],elapsed=terminal['elapsed'],state=terminal['state'],observer_success=True)
probe=read(p/'science/runtime_probe.json')
assert probe['source']==source and probe['objective_evaluations']==0 and not probe['corpus_overlap'] and probe['canonical_coverage']
n=probe['numerical_probe']
assert n['passed'] and n['backend']=='gpu' and n['objective_evaluations']==0
assert n['maximum_no_reset_error']<=1e-14 and n['extra_seconds']<=.01
assert n['corrected_slots']==list(range(0,16,2))
assert read(p/'science/probe_process_gate.json')['gpu_context_absent']
validate_runtime_provenance(probe['runtime'],expected_evaluator=rules.EVALUATOR)
identity=probe['identity'];opt,proposal=rules.seeds(topology)
assert identity['base_hash']==rules.FRESH_BASES[topology] and identity['topology_seed']==topology
assert (identity['optimizer_seed'],identity['proposal_seed'])==(opt,proposal)
original=sha(ASSETS/'rank4_compatible.py');rows=[];raw_rows={}
for index,method in enumerate(rules.run_methods(topology)):
 q=p/'science/raw'/f'{method}-result.json';row=read(q)
 assert row['age_arm_index']==index and row['topology']==topology
 assert verify_screen(row,q,original)==row['screen_audit']['validation']
 checked=validate(row,probe,source,age_stage='mixed-development')
 assert checked==read(q.with_name(f'{method}-validation.json'))
 raw_rows[method]=row;rows.append(checked)
summary=read(p/'science/summary.json')
assert summary['source']==source and summary['status']=='success' and not summary['failures']
assert summary['rows']==rows and summary['paired_screen']==compare_pair(raw_rows)
assert not summary['promotion_authorized']
print(json.dumps(dict(passed=True,topology=topology,capture_hashes_sha256=sha(p/'hashes.json'),accounting_sha256=sha(p/'accounting.json'),lifecycle=lifecycle,rows=rows,paired_screen=summary['paired_screen'],raw_hashes={m:sha(p/'science/raw'/f'{m}-result.json') for m in raw_rows})))
'''
