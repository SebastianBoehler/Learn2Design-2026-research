"""Specialize retained, tested one-lane supervision without altering old sources."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import zipfile
from lab.final_round_campaign.package import ROOT,encoded,digest
from lab.block_basin_campaign.controls import verify_source

TEMPLATE = ROOT/'run_data/pbs-20261004/retained-v1'
CAMPAIGN = 'GHB-20261005'
REMOTE = '/mnt/lustre/work/gehler/gfh527/learn2design/ghb-20261005'
FINISH = '2026-10-06T09:00:00+02:00'
SCIENCE_FINISH = '2026-10-06T08:15:00+02:00'
LANE_SECONDS = 52800
GPU_SECONDS = 53040


def specialize(name,text):
    replacements = {'block_basin_campaign':'gradient_hop_campaign',
        'block_basin_validation':'gradient_hop_validation','block_basin_package':'gradient_hop_package',
        'PBS':'GHB','pbs-20261004':'ghb-20261005','GHB-20261004':CAMPAIGN,
        '2026-10-05T09:00:00':'2026-10-06T09:00:00',
        '2026-10-05T08:15:00':'2026-10-06T08:15:00',
        '36000':'52800','39600':'79200','len(item[\'panel\']) != 2':"len(item['panel']) != 3",
        'len(rows) != 3':'len(rows) != 4','[True,False,False]':'[True,False,False,False]',
        "len(set(lane['sequence'])) != 3":"len(set(lane['sequence'])) != 4",
        'science_arms=2,science_gpu_hours=8':'science_arms=3,science_gpu_hours=12',
        'block-basin-overnight.md':'gradient-hop-pilot-20261005.md',
        "('PBS',)":"('GHB',)",
        'one qualification and two complete science stages':'one qualification and three complete science stages',
        'two unscored contexts':'three unscored contexts',
        'qualification and two full':'qualification and three full',
        'public contexts and two full':'public contexts and three full',
        'A distinct search method; 09:00; up to 15 GPU hours; from the ground up new method':
            'agree, sounds good pls start this 5th lane then pls; three full arms; up to15GPU hours',
    }
    for old,new in replacements.items(): text = text.replace(old,new)
    if name=='contract':
        text = text.replace("LATEST = (datetime.fromisoformat(SCIENCE_FINISH)-timedelta(seconds=LANE_SECONDS)).isoformat()",
            "LATEST = '2026-10-05T16:30:00+02:00'")
    if name=='controls':
        text = text.replace("required.update('repo/lab/block_basin_method/'+n+'.py' for n in\n                    ('__init__','algorithm','space','donors','evidence'))",
            "required.update('repo/lab/gradient_hop_method/'+n+'.py' for n in\n                    ('__init__','algorithm','policy','evaluation'))\n    required.update('repo/lab/block_basin_method/'+n+'.py' for n in\n                    ('__init__','space','donors','evidence'))")
    return text


def package(output):
    from lab.gradient_hop_method.algorithm import source_identity
    manifest = verify_source(TEMPLATE)
    if manifest['source_sha256']!='48ff85be6c85c63d7ea37a29cc5967095042f2ba18f533599d66d14c14f6c249':
        raise ValueError('retained template identity differs')
    with zipfile.ZipFile(TEMPLATE/'packages/PBS.zip') as archive:
        names = ('assets/dataset.h5','assets/canonical_index.npz','requirements.txt',
                 'REFERENCE_LICENSE.txt','REFERENCE_PROVENANCE.json')
        members = {n:archive.read(n) for n in names}
    members['lab/__init__.py'] = b''
    for path in sorted((ROOT/'lab/gradient_hop_method').glob('*.py')):
        members[path.relative_to(ROOT).as_posix()] = path.read_bytes()
    for name in ('__init__','space','donors','evidence'):
        path = ROOT/f'lab/block_basin_method/{name}.py'
        if digest(path.read_bytes())!=manifest['files']['repo/'+path.relative_to(ROOT).as_posix()]:
            raise ValueError('retained public-resource helper differs')
        members[path.relative_to(ROOT).as_posix()] = path.read_bytes()
    members['submission.py'] = b'''from pathlib import Path
from dfbench import OptimizationAlgorithm,AlgorithmType
from jax import config
from lab.gradient_hop_method.algorithm import Algorithm
class MyAlgorithm(OptimizationAlgorithm):
    algorithm_type = AlgorithmType.GRADIENT_BASED
    algorithm_str = 'gradient_guided_basin_hopping'
    def __init__(self):
        config.update('jax_enable_x64',True)
        self.algorithm = Algorithm(Path(__file__).resolve().parent/'assets')
    def optimize(self,objective,init_params=None,random_seed=None,**kwargs):
        return self.algorithm.optimize(objective,init_params,random_seed,**kwargs)
'''
    members['ATTRIBUTION.md'] = b'GHB uses new projected conjugate-gradient search and refined component basin hops. Public donor data and bounded-coordinate helpers are attributed reused resources. No native Adam or PBS polling loop is included. See REFERENCE_PROVENANCE.json and REFERENCE_LICENSE.txt.\n'
    files = {n:digest(b) for n,b in sorted(members.items())}
    identity = dict(method='GHB',members=files,source_sha256=digest(encoded(files)),
        algorithm_fork_sha256=source_identity()['fork_sha256'],qualified=False,uploaded=False,
        intervention='Independent projected nonlinear conjugate gradient and refined basin hopping')
    members['SCIENTIFIC_IDENTITY.json'] = encoded(identity)
    with zipfile.ZipFile(output,'x',compression=zipfile.ZIP_DEFLATED) as archive:
        for name,data in sorted(members.items()):
            item = zipfile.ZipInfo(name,date_time=(2026,10,5,0,0,0))
            item.compress_type=zipfile.ZIP_DEFLATED; item.external_attr=0o600<<16
            archive.writestr(item,data)
    return digest(Path(output).read_bytes())


def prepare(output,package_path,contexts):
    output = Path(output).resolve(); package_path = Path(package_path).resolve(strict=True)
    contexts = Path(contexts).resolve(strict=True)
    manifest = verify_source(TEMPLATE)
    with tempfile.TemporaryDirectory(prefix='ghb-supervisor-') as raw:
        temporary = Path(raw)
        folder = temporary/'lab/gradient_hop_campaign'; folder.mkdir(parents=True)
        # Execution templates come from the exact closed PBS source, not mutable live code.
        for name in ('__init__','contract','controls','driver','manager','infra','launch','observe','prepare'):
            source = TEMPLATE/f'repo/lab/block_basin_campaign/{name}.py'
            (folder/(name+'.py')).write_text(specialize(name,source.read_text()))
        prepare_path = folder/'prepare.py'
        text = prepare_path.read_text().replace("ROOT=Path(__file__).resolve().parents[2]",'ROOT=Path('+repr(str(ROOT))+')')
        text = text.replace("'lab/gradient_hop_campaign','lab/campaigns'",repr(str(folder))+",'lab/campaigns'")
        text = text.replace("members['repo/'+path.relative_to(ROOT).as_posix()]=path.read_bytes()",
            "members['repo/lab/gradient_hop_campaign/'+path.name if path.is_relative_to(Path("+repr(str(folder))+")) else 'repo/'+path.relative_to(ROOT).as_posix()]=path.read_bytes()")
        text = text.replace("for name in ('gradient_hop_package','gradient_hop_validation'):","for name in ('gradient_hop_validation',):")
        text = text.replace("for path in (ROOT/'lab/block_basin_method').glob('*.py'):",
            "for path in [*(ROOT/'lab/gradient_hop_method').glob('*.py'), *[ROOT/f'lab/block_basin_method/{n}.py' for n in ('__init__','space','donors','evidence')]]:")
        text = text.replace("science_arms=2",'science_arms=3')
        text = text.replace("files={name:hashlib.sha256", "members['repo/lab/gradient_hop_campaign/prepare.py']=(ROOT/'lab/gradient_hop_campaign/prepare.py').read_bytes()\n    files={name:hashlib.sha256")
        prepare_path.write_text(text)
        controls_path = folder/'controls.py'
        controls_path.write_text(controls_path.read_text().replace(",'repo/lab/gradient_hop_package.py'",''))
        # Load the generated closure as an isolated module while using retained support code.
        runner = "import sys; sys.path[:0]="+repr([str(temporary),str(ROOT)])+"; import lab; lab.__path__.insert(0,"+repr(str(temporary/'lab'))+"); from lab.gradient_hop_campaign.prepare import prepare; print(prepare("+repr(str(output))+","+repr(str(package_path))+","+repr(str(contexts))+"))"
        result = subprocess.run([str(ROOT/'.venv/bin/python'),'-I','-B','-c',runner],
            capture_output=True,text=True,check=True)
    own = json.loads((output/'source-manifest.json').read_text())
    return dict(source_sha256=own['source_sha256'],maximum_gpu_hours=GPU_SECONDS/3600,
        template_source_sha256=manifest['source_sha256'],science_arms=3,objective_evaluations=0,
        preparation_stdout=result.stdout.strip())


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True); parser.add_argument('--package',type=Path,required=True)
    parser.add_argument('--contexts',type=Path,required=True)
    args = parser.parse_args(); print(json.dumps(prepare(args.output,args.package,args.contexts),indent=2))
