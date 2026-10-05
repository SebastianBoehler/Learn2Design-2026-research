"""Scope runtime identity to this Slurm step and its single active CUDA device."""
import ctypes
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import pwd
import re
import subprocess
import sys


def with_memory_request(policy, requested_bytes):
    """Bind requested RAM to Slurm's exact page-rounded cgroup hard limit."""
    percent, page = policy['allowed_ram_percent'], policy['page_size_bytes']
    if any(type(value) is not int or value <= 0 for value in (requested_bytes, percent, page)):
        raise ValueError('memory request, RAM percentage and page size must be positive integers')
    hard_limit = (requested_bytes * percent // 100) // page * page
    return dict(policy, memory_request_bytes=requested_bytes, memory_limit_bytes=hard_limit)


def memory_limit():
    """Read effective limits along this process's own cgroup ancestry."""
    entries = [line.split(':', 2) for line in Path('/proc/self/cgroup').read_text().splitlines()]
    mounts = []
    for line in Path('/proc/self/mountinfo').read_text().splitlines():
        left, right = line.split(' - ', 1)
        a, b = left.split(), right.split()
        if b[0] in ('cgroup', 'cgroup2'):
            mounts.append((a[3], Path(a[4]), b))
    limits = []
    for _, controllers, location in entries:
        v2 = controllers == ''
        if not v2 and 'memory' not in controllers.split(','):
            continue
        for mount_root, mount, details in mounts:
            if (v2 and details[0] != 'cgroup2') or (
                    not v2 and (details[0] != 'cgroup' or 'memory' not in details[2].split(','))):
                continue
            relative = Path(location).relative_to(mount_root)
            current = mount / relative
            filename = 'memory.max' if v2 else 'memory.limit_in_bytes'
            while current.is_relative_to(mount):
                path = current / filename
                if path.exists():
                    value = path.read_text().strip()
                    if value != 'max':
                        limits.append((int(value), str(current)))
                if current == mount:
                    break
                current = current.parent
    if not limits:
        raise ValueError('cannot verify this participant cgroup memory cap')
    limit = min(value for value, _ in limits)
    return limit, sorted(path for value, path in limits if value == limit)


def cuda_major(version):
    match = re.search(r'cuda\s*[:=]?\s*(\d+)(?:\.(\d+))?', version, re.I)
    if not match:
        raise ValueError('active GPU backend does not identify CUDA version')
    value = int(match.group(1))
    return value // 1000 if value >= 1000 else value


def pci_identity(value):
    domain, bus, device, function = re.split(r'[:.]', value.strip())
    return f'{int(domain, 16):08x}:{int(bus, 16):02x}:{int(device, 16):02x}.{int(function, 16):x}'


def visible_gpu_pci():
    """Read CUDA's visible ordinal zero, independently of Slurm's physical ID."""
    libraries = set()
    for distribution in importlib.metadata.distributions():
        if distribution.metadata['Name'].lower().startswith('nvidia-'):
            for member in distribution.files or ():
                if str(member).endswith('/libcudart.so.13'):
                    libraries.add(Path(distribution.locate_file(member)).resolve())
    if len(libraries) != 1:
        raise ValueError('cannot identify exactly one installed CUDA 13 runtime library')
    library = ctypes.CDLL(str(libraries.pop()))
    result = ctypes.create_string_buffer(32)
    function = library.cudaDeviceGetPCIBusId
    function.argtypes = [ctypes.POINTER(ctypes.c_char), ctypes.c_int, ctypes.c_int]
    function.restype = ctypes.c_int
    status = function(result, len(result), 0)
    if status != 0:
        raise ValueError(f'CUDA visible-device PCI query failed with status {status}')
    return pci_identity(result.value.decode('ascii'))


def visible_gpu_identity():
    """Use CUDA's visible PCI address; Slurm GPU numbers are not NVML ordinals."""
    visible_pci = visible_gpu_pci()
    rows = subprocess.run(['nvidia-smi', '--id=' + visible_pci,
        '--query-gpu=uuid,name,driver_version,pci.bus_id', '--format=csv,noheader'],
        capture_output=True, text=True, check=True, timeout=15).stdout.strip().splitlines()
    if len(rows) != 1:
        raise ValueError('visible PCI query returned a different GPU count')
    gpu_uuid, name, driver, pci = [value.strip() for value in rows[0].split(',')]
    if pci_identity(pci) != visible_pci:
        raise ValueError('NVML GPU identity differs from the active CUDA PCI device')
    return dict(gpu_uuid=gpu_uuid, gpu_name=name, driver_version=driver,
                visible_gpu_pci=visible_pci, gpu_pci=pci_identity(pci))


def compatibility(runtime):
    keys = ('gpu_name', 'platform_version', 'backend', 'x64', 'packages',
            'evaluator_distributions', 'python', 'python_flags', 'os_release', 'cpu_models',
            'execution_environment')
    return hashlib.sha256(json.dumps({key: runtime[key] for key in keys},
                                     sort_keys=True).encode()).hexdigest()


def check(runtime, policy):
    if (runtime['gpu_name'] != policy['gpu_name'] or runtime['gpu_count'] != 1
            or runtime['backend'] != 'gpu' or runtime['x64'] != policy['x64']
            or cuda_major(runtime['platform_version']) != policy['cuda_major']):
        raise ValueError('active GPU, precision or CUDA runtime differs')
    if runtime['packages'] != policy['packages']:
        raise ValueError('installed package versions differ')
    if runtime['slurm'] != policy['slurm']:
        raise ValueError('Slurm cluster, account, partition or user differs')
    expected_limit = with_memory_request(policy, policy['memory_request_bytes'])['memory_limit_bytes']
    if policy['memory_limit_bytes'] != expected_limit:
        raise ValueError('declared memory hard cap differs from request and Slurm cgroup policy')
    if (runtime['cpu_count'] != policy['cpu_limit']
            or runtime['memory_limit_bytes'] != expected_limit):
        raise ValueError('participant CPU or cgroup memory allocation differs')
    if not all(runtime[key] for key in ('job_id', 'step_id', 'gpu_uuid')):
        raise ValueError('incomplete participant job, step or GPU identity')
    if runtime['visible_gpu_pci'] != runtime['gpu_pci']:
        raise ValueError('active CUDA device is not this Slurm step GPU')
    if runtime['runtime_compatibility_sha256'] != compatibility(runtime):
        raise ValueError('runtime compatibility fingerprint differs')
    if (len(runtime['cpu_affinity']) != runtime['cpu_count']
            or len(set(runtime['cpu_affinity'])) != runtime['cpu_count']
            or not runtime['memory_limit_cgroups']):
        raise ValueError('CPU affinity or effective cgroup identity is incomplete')


def capture(policy):
    import jax
    from jax.extend import backend
    devices = jax.devices()
    scoped_gpu = os.environ.get('SLURM_STEP_GPUS', '')
    if not re.fullmatch(r'(?:\d+|GPU-[a-fA-F0-9-]+)', scoped_gpu):
        raise ValueError('exact single Slurm step GPU identity is unavailable')
    gpu = visible_gpu_identity()
    distributions = {}
    for package in ('dfbench', 'differometor'):
        distribution = importlib.metadata.distribution(package)
        distributions[package] = {}
        for member in ('RECORD', 'METADATA'):
            contents = distribution.read_text(member)
            if contents is None:
                raise ValueError(f'evaluator distribution lacks {member}: {package}')
            distributions[package][member] = hashlib.sha256(contents.encode()).hexdigest()
    cpuinfo = Path('/proc/cpuinfo').read_text()
    memory_bytes, memory_cgroups = memory_limit()
    affinity = sorted(os.sched_getaffinity(0))
    runtime = dict(**gpu,
        gpu_count=len(devices), device_kinds=[device.device_kind for device in devices],
        platform_version=backend.get_backend().platform_version,
        backend=jax.default_backend(), x64=bool(jax.config.jax_enable_x64),
        packages={key: importlib.metadata.version(key) for key in policy['packages']},
        slurm=dict(cluster=os.environ.get('SLURM_CLUSTER_NAME'),
                   account=os.environ.get('SLURM_JOB_ACCOUNT'),
                   partition=os.environ.get('SLURM_JOB_PARTITION'),
                   user=pwd.getpwuid(os.getuid()).pw_name),
        job_id=os.environ.get('SLURM_JOB_ID'), step_id=os.environ.get('SLURM_STEP_ID'),
        cpu_count=len(affinity), cpu_affinity=affinity, memory_limit_bytes=memory_bytes,
        memory_limit_cgroups=memory_cgroups,
        cuda_visible_devices=os.environ.get('CUDA_VISIBLE_DEVICES'),
        slurm_step_gpus=scoped_gpu, python=platform.python_version(),
        python_flags={key: getattr(sys.flags, key) for key in
                      ('isolated', 'ignore_environment', 'hash_randomization', 'dont_write_bytecode')},
        platform=platform.platform(), hostname=platform.node(), evaluator_distributions=distributions,
        execution_environment={key: value for key, value in os.environ.items()
            if key.startswith(('JAX_', 'XLA_', 'OMP_')) or key in
                ('PYTHONHASHSEED', 'OPENBLAS_NUM_THREADS', 'APPTAINER_CONTAINER', 'SINGULARITY_CONTAINER')},
        cpu_models=sorted(set(re.findall(r'^model name\s*:\s*(.+)$', cpuinfo, re.M))),
        cpuinfo=cpuinfo, os_release=Path('/etc/os-release').read_text())
    runtime['runtime_compatibility_sha256'] = compatibility(runtime)
    return runtime
