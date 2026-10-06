"""Own method package with exact attributed donor resources from retained PBS."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile
from lab.gradient_de_package import TEMPLATE,HELPERS,retained_template
from lab.final_round_campaign.package import ROOT,encoded


def sha(data): return hashlib.sha256(data).hexdigest()


def build(output):
    from lab.trust_basin_method.algorithm import source_identity
    manifest = retained_template()
    with zipfile.ZipFile(TEMPLATE/'packages/PBS.zip') as reference:
        names = ('assets/dataset.h5','assets/canonical_index.npz','requirements.txt',
                 'REFERENCE_LICENSE.txt','REFERENCE_PROVENANCE.json')
        members = {name:reference.read(name) for name in names}
    members['lab/__init__.py'] = b''
    for path in sorted((ROOT/'lab/trust_basin_method').glob('*.py')):
        members[path.relative_to(ROOT).as_posix()] = path.read_bytes()
    for name in HELPERS:
        path = ROOT/f'lab/block_basin_method/{name}.py'
        relative = path.relative_to(ROOT).as_posix()
        if sha(path.read_bytes())!=manifest['files']['repo/'+relative]:
            raise ValueError('retained public helper differs')
        members[relative] = path.read_bytes()
    members['submission.py'] = b'''from pathlib import Path
from dfbench import OptimizationAlgorithm,AlgorithmType
from jax import config
from lab.trust_basin_method.algorithm import Algorithm
class MyAlgorithm(OptimizationAlgorithm):
    algorithm_type = AlgorithmType.GRADIENT_BASED
    algorithm_str = 'measured_radius_capped_armijo_lbfgs_basin_search'
    def __init__(self):
        config.update('jax_enable_x64',True)
        self.algorithm = Algorithm(Path(__file__).resolve().parent/'assets')
    def optimize(self,objective,init_params=None,random_seed=None,**kwargs):
        return self.algorithm.optimize(objective,init_params,random_seed,**kwargs)
'''
    members['ATTRIBUTION.md'] = (
        'MTB implements independent measured radius-capped Armijo L-BFGS basin search. '
        'Public donor data and strict canonical transplant/evidence helpers are '
        'attributed retained PBS resources. No N Adam, GADE DE/Adam or PBS polling '
        'loop is included. See REFERENCE_PROVENANCE.json and REFERENCE_LICENSE.txt.\n').encode()
    files = {name:sha(data) for name,data in sorted(members.items())}
    identity = dict(method='MTB',members=files,source_sha256=sha(encoded(files)),
        algorithm_fork_sha256=source_identity()['fork_sha256'],qualified=False,uploaded=False,
        intervention='measured acceptance and curvature in sigmoid coordinates; explicit basin renewal')
    members['SCIENTIFIC_IDENTITY.json'] = encoded(identity)
    output = Path(output).resolve(); output.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    with zipfile.ZipFile(output,'x',compression=zipfile.ZIP_DEFLATED) as archive:
        for name,data in sorted(members.items()):
            item = zipfile.ZipInfo(name,date_time=(2026,10,6,0,0,0))
            item.compress_type=zipfile.ZIP_DEFLATED; item.external_attr=0o600<<16
            archive.writestr(item,data)
    output.chmod(0o600)
    return dict(zip_sha256=sha(output.read_bytes()),scientific_identity=identity)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True)
    print(json.dumps(build(parser.parse_args().output),indent=2))
