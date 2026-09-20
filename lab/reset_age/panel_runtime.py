"""Preregistered compatibility projection for two distinct confirmation allocations."""
import csv
import re
from lab.public_reference.runner import PACKAGES
from lab.campaigns.runtime_provenance import (
    ENVIRONMENT_KEYS, canonical_fingerprint, validate_runtime_provenance)
from .protocol import Contract
from .panel_setup import require_environment

REQUIRED = {'dfbench', 'differometor', 'jax', 'jaxlib', 'jax-cuda13-plugin',
            'jax-cuda13-pjrt', 'numpy', 'optax', 'h5py'}
PACKAGE_FIELDS = ('version', 'metadata_sha256', 'normalized_record_sha256')
PINNED = {name.split('[')[0]:version for name,version in (p.split('==') for p in PACKAGES)}
PINNED.update({name:PINNED['jax'] for name in ('jaxlib','jax-cuda13-plugin','jax-cuda13-pjrt')})


def normalized(runtime):
    validate_runtime_provenance(runtime)
    require_environment(runtime['environment'])
    try:
        jax = runtime['jax']
        if jax['enable_x64'] is not True or jax['default_backend'] != 'gpu' or len(jax['devices']) != 1:
            raise ValueError('confirmation requires one float64 GPU')
        device = jax['devices'][0]
        if device['device_kind'] != Contract.GPU:
            raise ValueError('confirmation accelerator class differs')
        inventory = runtime['resolved_distributions']
        if not REQUIRED <= inventory.keys():
            raise ValueError('confirmation CUDA/package inventory incomplete')
        packages = {name:{k:row[k] for k in PACKAGE_FIELDS} for name,row in inventory.items()}
        if any(not row[k] for row in packages.values() for k in PACKAGE_FIELDS):
            raise ValueError('confirmation package lacks normalized installation identity')
        if any(packages[name]['version'] != version for name,version in PINNED.items()):
            raise ValueError('confirmation package differs from pinned version')
        gpu_rows = list(csv.reader(runtime['nvidia_smi'].splitlines(), skipinitialspace=True))
        if len(gpu_rows) != 1 or len(gpu_rows[0]) != 6:
            raise ValueError('confirmation requires complete single-GPU driver provenance')
        gpu = gpu_rows[0]
        if (gpu[0] != Contract.GPU
                or not re.fullmatch(r'GPU-[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}',gpu[1])
                or not gpu[2].isdigit() or int(gpu[2]) <= 0
                or not re.fullmatch(r'\d+(?:\.\d+)+',gpu[3])
                or not re.fullmatch(r'\d+\.\d+',gpu[4]) or float(gpu[4]) <= 0
                or not re.fullmatch(r'[0-9a-fA-F]{4,8}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}\.[0-7]',gpu[5])
                or device['platform'] != 'gpu' or not re.search(r'cuda\s+\d+',device['platform_version'])
                or not device['runtime_type'] or device['runtime_type'] == 'unknown'):
            raise ValueError('incomplete confirmation GPU/CUDA runtime identity')
        return dict(evaluator=runtime['evaluator_fingerprint'],
            evaluator_sources=runtime['evaluator_sources'], packages=runtime['packages'],
            resolved_distributions=packages,
            environment={k:runtime['environment'][k] for k in (*ENVIRONMENT_KEYS,'JAX_ENABLE_COMPILATION_CACHE','PYTHONDONTWRITEBYTECODE')
                         if k != 'CUDA_VISIBLE_DEVICES'},
            process={k:runtime['process'][k] for k in ('python','implementation','platform','machine')},
            device={k:device[k] for k in ('device_kind','platform','platform_version','runtime_type')},
            gpu_driver={k:gpu[i] for k,i in [('name',0),('memory',2),('driver',3),('compute',4)]})
    except (KeyError, TypeError, AttributeError) as error:
        raise ValueError('incomplete confirmation runtime provenance') from error


def compare_runtime(first, second):
    a, b = normalized(first), normalized(second)
    differences = sorted(k for k in a if a[k] != b[k])
    if differences:
        raise ValueError('confirmation runtime compatibility differs: '+', '.join(differences))
    return dict(passed=True, compatibility_sha256=canonical_fingerprint(a),
                physical_identity_equality_required=False)
