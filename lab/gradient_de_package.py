"""Package GADE with attributed frozen public donors and exact helper closure."""
import argparse
import json
from pathlib import Path
import zipfile
from lab.final_round_campaign.package import ROOT, digest, encoded

TEMPLATE = ROOT/'run_data/pbs-20261004/retained-v1'
TEMPLATE_SOURCE = '48ff85be6c85c63d7ea37a29cc5967095042f2ba18f533599d66d14c14f6c249'
HELPERS = ('__init__','space','donors','evidence')


def retained_template():
    from lab.block_basin_campaign.controls import verify_source
    manifest = verify_source(TEMPLATE)
    if manifest['source_sha256'] != TEMPLATE_SOURCE:
        raise ValueError('closed retained PBS template differs')
    return manifest


def build(output):
    from lab.gradient_de_method.algorithm import source_identity
    output = Path(output).resolve()
    manifest = retained_template()
    with zipfile.ZipFile(TEMPLATE/'packages/PBS.zip') as reference:
        names = ('assets/dataset.h5','assets/canonical_index.npz','requirements.txt',
                 'REFERENCE_LICENSE.txt','REFERENCE_PROVENANCE.json')
        members = {name:reference.read(name) for name in names}
    members['lab/__init__.py'] = b''
    for path in sorted((ROOT/'lab/gradient_de_method').glob('*.py')):
        members[path.relative_to(ROOT).as_posix()] = path.read_bytes()
    for name in HELPERS:
        path = ROOT/f'lab/block_basin_method/{name}.py'
        relative = path.relative_to(ROOT).as_posix()
        if digest(path.read_bytes()) != manifest['files']['repo/'+relative]:
            raise ValueError('attributed frozen public-resource helper differs: '+name)
        members[relative] = path.read_bytes()
    members['submission.py'] = b'''from pathlib import Path
from dfbench import OptimizationAlgorithm,AlgorithmType
from jax import config
from lab.gradient_de_method.algorithm import Algorithm
class MyAlgorithm(OptimizationAlgorithm):
    algorithm_type = AlgorithmType.GRADIENT_BASED
    algorithm_str = 'gradient_assisted_differential_evolution'
    def __init__(self):
        config.update('jax_enable_x64',True)
        self.algorithm = Algorithm(Path(__file__).resolve().parent/'assets')
    def optimize(self,objective,init_params=None,random_seed=None,**kwargs):
        return self.algorithm.optimize(objective,init_params,random_seed,**kwargs)
'''
    members['ATTRIBUTION.md'] = (
        'GADE implements independent gradient-assisted differential evolution. '
        'The public Differometor-30k donor data, canonical parameter index and '
        'physical-coordinate/data/evidence helpers are attributed retained resources. '
        'No N optimizer, PBS polling policy or GHB search loop is included. '
        'See REFERENCE_PROVENANCE.json and REFERENCE_LICENSE.txt.\n').encode()
    files = {name:digest(data) for name,data in sorted(members.items())}
    identity = dict(method='GADE', members=files, source_sha256=digest(encoded(files)),
        algorithm_fork_sha256=source_identity()['fork_sha256'], qualified=False, uploaded=False,
        intervention='Independent population differential evolution with full-state local gradient refinement')
    members['SCIENTIFIC_IDENTITY.json'] = encoded(identity)
    output.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    with zipfile.ZipFile(output,'x',compression=zipfile.ZIP_DEFLATED) as archive:
        for name,data in sorted(members.items()):
            item = zipfile.ZipInfo(name,date_time=(2026,10,5,0,0,0))
            item.compress_type = zipfile.ZIP_DEFLATED
            item.external_attr = 0o600<<16
            archive.writestr(item,data)
    output.chmod(0o600)
    return dict(zip_sha256=digest(output.read_bytes()),scientific_identity=identity)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    row = build(parser.parse_args().output)
    print(json.dumps(dict(zip_sha256=row['zip_sha256'],
                         source_sha256=row['scientific_identity']['source_sha256'])))
