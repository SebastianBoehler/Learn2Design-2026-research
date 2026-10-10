"""Allocated CUDA identity and exact contemporaneous runtime compatibility."""
from __future__ import annotations

import csv
import ctypes
import importlib.metadata
from io import StringIO
import os
from pathlib import Path
import socket
import pwd

from lab.campaigns.runtime_provenance import ENVIRONMENT_KEYS
from lab.campaigns.runtime_provenance_v2 import collect_runtime_provenance_v2

GPU = 'NVIDIA A100-PCIE-40GB'
MEMORY_MIB = 40960


def allocation_facts() -> dict:
    return dict(job_id=os.environ.get('SLURM_JOB_ID'), host=socket.gethostname(),
                user=pwd.getpwuid(os.getuid()).pw_name,
                environment={k: v for k, v in os.environ.items()
                             if k.startswith(('SLURM_', 'CUDA_', 'JAX_', 'XLA_'))},
                cgroup=Path('/proc/self/cgroup').read_text())


def validate_allocation(facts: dict, target: dict) -> None:
    env, job = facts['environment'], facts['job_id']
    expected = dict(SLURM_CLUSTER_NAME=target['cluster'], SLURM_JOB_USER=target['user'],
                    SLURM_JOB_ACCOUNT=target['account'], SLURM_JOB_PARTITION=target['partition'],
                    SLURM_JOB_QOS=target['qos'], SLURM_NTASKS='1', SLURM_NNODES='1',
                    SLURM_CPUS_PER_TASK=str(target['cpus']), SLURM_MEM_PER_NODE=str(target['memory_mib']))
    if (not isinstance(job, str) or not job.isdigit() or facts['user'] != target['user']
            or any(env.get(key) != value for key, value in expected.items())
            or f'/job_{job}/' not in facts['cgroup']):
        raise ValueError('allocated Slurm identity, resource, or cgroup mismatch')
    gpus = env.get('SLURM_JOB_GPUS', '').split(',')
    if len(gpus) != 1 or not gpus[0] or env.get('SLURM_GPUS_ON_NODE') != '1':
        raise ValueError('worker requires one allocated Slurm CUDA GPU')
    if env.get('JAX_PLATFORMS') != 'cuda':
        raise ValueError('JAX_PLATFORMS=cuda is required; CPU fallback is forbidden')
    if facts['host'].split('.')[0] in {'galvani-cn213', 'cn213'}:
        raise ValueError('cn213 is excluded from this campaign')


def allocated_cuda_identity() -> dict:
    """Read PCI for runtime-visible CUDA ordinal 0, never a physical ordinal guess."""
    distribution = importlib.metadata.distribution('nvidia-cuda-runtime')
    libraries = [distribution.locate_file(path) for path in distribution.files
                 if Path(path).name.startswith('libcudart.so.') and '.so.' in str(path)]
    if len(libraries) != 1:
        raise ValueError('expected one installed CUDA13 runtime shared library')
    library = ctypes.CDLL(str(libraries[0]))
    count = ctypes.c_int()
    library.cudaGetDeviceCount.argtypes = [ctypes.POINTER(ctypes.c_int)]
    if library.cudaGetDeviceCount(ctypes.byref(count)) != 0 or count.value != 1:
        raise ValueError('CUDA runtime does not expose exactly one allocated device')
    pci = ctypes.create_string_buffer(32)
    library.cudaDeviceGetPCIBusId.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
    if library.cudaDeviceGetPCIBusId(pci, len(pci), 0) != 0:
        raise ValueError('CUDA PCI identity query failed')
    return dict(pci_bus_id=pci.value.decode(), visible_ordinal=0,
                cuda_runtime_library=str(libraries[0]))


def _pci(value: str) -> tuple[int, int, int, int]:
    domain, bus, device = value.split(':')
    slot, function = device.split('.')
    return tuple(int(part, 16) for part in (domain, bus, slot, function))


def validate_gpu(runtime: dict, allocated: dict) -> dict:
    jax = runtime['jax']
    devices = jax['devices']
    if (jax['default_backend'] != 'gpu' or not jax['enable_x64'] or len(devices) != 1
            or devices[0]['platform'] != 'gpu' or devices[0]['device_kind'] != GPU):
        raise ValueError('JAX requires one exact A100-PCIE-40GB GPU and x64')
    rows = list(csv.reader(StringIO(runtime['nvidia_smi'] or '')))
    matches = [row for row in rows if len(row) == 6
               and _pci(row[5].strip()) == _pci(allocated['pci_bus_id'])]
    if len(matches) != 1:
        raise ValueError('allocated CUDA PCI must match exactly one nvidia-smi device/UUID')
    name, uuid, memory, driver, compute, pci = (part.strip() for part in matches[0])
    if name != GPU or int(memory) != MEMORY_MIB or _pci(pci) != _pci(allocated['pci_bus_id']):
        raise ValueError('allocated GPU model, memory, or CUDA-to-PCI identity mismatch')
    if not driver or compute != '8.0' or not uuid.startswith('GPU-'):
        raise ValueError('allocated GPU driver or compute capability missing/mismatched')
    return dict(name=name, uuid=uuid, memory_mib=int(memory), driver_version=driver,
                compute_capability=compute, pci_bus_id=pci)


def compatibility(runtime: dict) -> dict:
    """Match numerical software/environment; UUID, host, and timestamps remain receipts."""
    return dict(python=runtime['process']['python'],
                driver_version=runtime['cuda']['driver_version'], cuda_major=runtime['cuda']['major'],
                os=runtime['host']['os'],
                package_versions={k: v['version'] for k, v in runtime['packages'].items() if v is not None},
                package_identities={k: v for k, v in runtime['packages'].items() if v is not None},
                evaluator_sources=runtime['evaluator_sources'],
                environment={k: runtime['environment'][k] for k in ENVIRONMENT_KEYS
                             if k != 'CUDA_VISIBLE_DEVICES'})


def collect_allocated_runtime() -> dict:
    import jax
    jax.config.update('jax_enable_x64', True)
    allocated = allocated_cuda_identity()
    runtime = collect_runtime_provenance_v2()
    gpu = validate_gpu(runtime, allocated)
    # v2's convenience parser expects one physical row; allocated PCI selection is authoritative here.
    runtime_compatibility = compatibility(runtime)
    runtime_compatibility['driver_version'] = gpu['driver_version']
    if runtime_compatibility['cuda_major'] != 13 or not runtime_compatibility['os']:
        raise ValueError('CUDA13 and operating-system provenance are required')
    return dict(full_runtime=runtime, allocated_cuda=allocated,
                gpu_identity=gpu, runtime_compatibility=runtime_compatibility)


def validate_compatibility(actual: dict, expected: dict) -> None:
    for key in ('python', 'evaluator_sources', 'environment', 'driver_version', 'cuda_major', 'os',
                'package_identities'):
        if actual[key] != expected[key]:
            raise ValueError(f'runtime compatibility mismatch: {key}')
    for name, version in expected['package_versions'].items():
        if actual['package_versions'].get(name) != version:
            raise ValueError(f'runtime package version mismatch: {name}')
