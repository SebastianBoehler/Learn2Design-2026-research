"""Small runtime boundary fixtures; no evaluator calls or scientific results."""
import copy
from lab.campaigns.runtime_provenance import ENVIRONMENT_KEYS, canonical_fingerprint


def resign(runtime):
    runtime['runtime_fingerprint'] = canonical_fingerprint(
        {k:v for k,v in runtime.items() if k != 'runtime_fingerprint'})
    return runtime


def runtime():
    names = ('dfbench', 'differometor', 'jax', 'jaxlib', 'jax-cuda13-plugin',
             'jax-cuda13-pjrt', 'numpy', 'optax', 'h5py')
    versions = dict(dfbench='0.3.3',differometor='0.0.5',jax='0.9.0.1',jaxlib='0.9.0.1',
                    numpy='2.4.6',optax='0.2.8',h5py='3.16.0')
    versions.update({'jax-cuda13-plugin':'0.9.0.1','jax-cuda13-pjrt':'0.9.0.1'})
    packages = {name:dict(version=versions[name], metadata_sha256='a'*64,
                         normalized_record_sha256='b'*64) for name in names}
    # Exact evaluator boundary identities; all other runtime fields are synthetic.
    packages['dfbench'] = dict(version='0.3.3',
        metadata_sha256='17f4a96496cdb00be0509024b01cfa7f594d41146eac327610ac055bde32cb0f',
        normalized_record_sha256='232e265d2f54c23e04994f29b240c2b8482ce1dd3021e79591cf00e21dd201a2')
    packages['differometor'] = dict(version='0.0.5',
        metadata_sha256='f15c7a89818741f7c09c0c21c07546003cc337b4e5a0f008bba1cee3a1aa4126',
        normalized_record_sha256='e3ce9842b13a74772e6d79b2fea690eb0e36d2d8f31162a9ba789de1f99d13bc')
    sources = dict(dfbench='e23605e0339c556ad836bc9c286e4619c236cf0dceb5a3f6d003a4851f4ea258',
                   differometor='ce6b54f02575d4e2d377f71cae02ff300c7754ce0fce753168c5bdafed5d4ec3')
    evaluator = canonical_fingerprint(dict(sources=sources,
        packages={name:packages[name] for name in sources}))
    return resign(dict(schema='learn2design.runtime-provenance.v1',
        packages=packages, evaluator_sources=sources, evaluator_fingerprint=evaluator,
        resolved_distributions={k:dict(v,record_sha256='d'*64) for k,v in packages.items()},
        environment=dict({k:None for k in ENVIRONMENT_KEYS},JAX_ENABLE_X64='1',PYTHONHASHSEED='0',
                         JAX_ENABLE_COMPILATION_CACHE='false',PYTHONDONTWRITEBYTECODE='1'),
        process=dict(python='3.11.13',implementation='CPython',machine='x86_64',platform='Linux'),
        jax=dict(default_backend='gpu',enable_x64=True,devices=[dict(id=0,
            process_index=0,device_kind='NVIDIA A100-PCIE-40GB',platform='gpu',
            platform_version='cuda 13000',runtime_type='pjrt_ifrt')]),
        nvidia_smi='NVIDIA A100-PCIE-40GB, GPU-11111111-1111-1111-1111-111111111111, 40960, 580.173.02, 8.0, 0000:01:00.0'))


def probes():
    row = dict(source='a'*64,topology=1000001,objective_evaluations=0,
        corpus_overlap=False,canonical_coverage=True,numerical_probe=dict(passed=True,
            objective_evaluations=0,backend='gpu',fixed_shape=[16,256],maximum_no_reset_error=0.,
            conservative_native_iteration_seconds=1.,maximum_fraction=.01,
            seconds_per_update={'True':[.0005]*5,'False':[.0004]*5},extra_seconds=.0005-.0004),
        runtime=runtime(),identity=dict(topology_seed=1000001,optimizer_seed=93101,
            proposal_seed=93201,base_hash='b'*64,population_sha256='c'*64,
            fork_fingerprints=['d'*64]*16))
    return [row,copy.deepcopy(row)]
