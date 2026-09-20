"""Local-only numerical review of hash-bound EXP122 retained arrays."""
import hashlib
import json
from pathlib import Path
import numpy as np
from lab.public_reference.screen_audit import array_identity


def checked(path,receipt):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=receipt['sha256']:
        raise ValueError('file hash mismatch: '+str(path))
    with np.load(path,allow_pickle=False) as archive:
        arrays = dict(archive)
    if set(arrays)!=set(receipt['arrays']):
        raise ValueError('array set mismatch')
    for name,array in arrays.items():
        if array_identity(array)!=receipt['arrays'][name] or not np.isfinite(array).all():
            raise ValueError('array mismatch/nonfinite: '+name)
    return arrays


def difference(first,second):
    first,second = np.asarray(first,dtype=float),np.asarray(second,dtype=float)
    delta = second-first
    norm = float(np.linalg.norm(first))
    flips = np.signbit(first)!=np.signbit(second)
    return dict(max_absolute=float(np.max(np.abs(delta))),
        relative_l2=float(np.linalg.norm(delta)/norm) if norm else None,
        rms=float(np.sqrt(np.mean(delta*delta))),sign_flips=int(flips.sum()),
        sign_flips_above_epsilon=int(np.count_nonzero(flips & (np.maximum(abs(first),abs(second))>1e-8))),
        sign_flip_max_magnitude=float(np.max(np.maximum(abs(first[flips]),abs(second[flips]))))
            if flips.any() else 0.)


def update(gradient):
    clipped = gradient*np.minimum(1.,1./(np.linalg.norm(gradient,axis=1,keepdims=True)+1e-12))
    return -.2*clipped/(np.abs(clipped)+1e-8)


def review(root):
    receipt_path = root/'observation-20260916-223452.json'
    receipt = json.loads(receipt_path.read_text())
    directory = root/'gradient-review'
    selected = json.loads((directory/'selected-start-receipts.json').read_text())
    output = {}
    for block in (2,3):
        lanes = {}
        for lane in ('a','b'):
            key = f'blocks/{block}/{lane}'
            row = receipt['data'][key+'/validated.json']['data']
            metadata = [*row['gradient_prefix'],row['refinement']['retained'],selected[key]]
            lanes[lane] = {item['file']:checked(directory/key/item['file'],item) for item in metadata}
        output[str(block)] = {name:{array:difference(lanes['a'][name][array],lanes['b'][name][array])
            for array in lanes['a'][name]} for name in lanes['a']}
        first,second = (lanes[lane]['gradient-prefix-1.npz']['gradients'] for lane in ('a','b'))
        output[str(block)]['first_adam_update'] = difference(update(first),update(second))
    return dict(source=receipt['deployment']['source'],
        receipt_sha256=hashlib.sha256(receipt_path.read_bytes()).hexdigest(),
        scope='Only blocks 2/3, lanes a/b; not complete campaign raw closure',comparisons=output)


if __name__=='__main__':
    from .protocol import ROOT
    from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
    root = ROOT/'run_data/exp122'
    result = review(root)
    frozen(root/'gradient-review/numerical-review.json',result)
    print(json.dumps(result,indent=2))
