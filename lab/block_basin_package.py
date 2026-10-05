"""Freeze independent PBS source with attributed public donor data."""
import argparse
import json
from pathlib import Path
import zipfile
from lab.final_round_campaign.package import ROOT,frozen_members,digest,encoded


def build(output):
    output = Path(output).resolve()
    _,reference,_ = frozen_members()
    names = ('assets/dataset.h5','assets/canonical_index.npz','requirements.txt',
             'REFERENCE_LICENSE.txt','REFERENCE_PROVENANCE.json')
    members = {n:reference[n] for n in names}
    members['lab/__init__.py'] = b''
    for path in sorted((ROOT/'lab/block_basin_method').glob('*.py')):
        members[path.relative_to(ROOT).as_posix()] = path.read_bytes()
    members['submission.py'] = b'''from pathlib import Path
from dfbench import OptimizationAlgorithm,AlgorithmType
from jax import config
from lab.block_basin_method.algorithm import Algorithm
class MyAlgorithm(OptimizationAlgorithm):
    algorithm_type = AlgorithmType.DERIVATIVE_FREE
    algorithm_str = 'physical_block_basin_search'
    def __init__(self):
        config.update('jax_enable_x64',True)
        self.algorithm = Algorithm(Path(__file__).resolve().parent/'assets')
    def optimize(self,objective,init_params=None,random_seed=None,**kwargs):
        return self.algorithm.optimize(objective,init_params,random_seed,**kwargs)
'''
    members['ATTRIBUTION.md'] = b'PBS search is new project code. Differometor-30k dataset and canonical public parameter index are preserved from the attributed submitted N package; no N optimizer code is included. See REFERENCE_PROVENANCE.json and REFERENCE_LICENSE.txt.\n'
    from lab.block_basin_method.algorithm import source_identity
    files = {n:digest(b) for n,b in sorted(members.items())}
    identity = dict(method='PBS',members=files,source_sha256=digest(encoded(files)),
        algorithm_fork_sha256=source_identity()['fork_sha256'],qualified=False,uploaded=False,
        intervention='New value-only component block search, physical/log chart, independent basin radii and incumbent-protected donor renewal')
    members['SCIENTIFIC_IDENTITY.json'] = encoded(identity)
    output.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    with zipfile.ZipFile(output,'x',compression=zipfile.ZIP_DEFLATED) as archive:
        for name,data in sorted(members.items()):
            item = zipfile.ZipInfo(name,date_time=(2026,10,4,0,0,0))
            item.compress_type=zipfile.ZIP_DEFLATED; item.external_attr=0o600<<16
            archive.writestr(item,data)
    output.chmod(0o600)
    return dict(zip_sha256=digest(output.read_bytes()),scientific_identity=identity)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument('--output',type=Path,required=True)
    row=build(parser.parse_args().output)
    print(json.dumps(dict(zip_sha256=row['zip_sha256'],source_sha256=row['scientific_identity']['source_sha256'])))
