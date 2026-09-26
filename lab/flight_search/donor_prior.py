"""Audited empirical joint designs; no simulator access or invented response labels."""
import ast
import hashlib
from pathlib import Path
import h5py
import numpy as np
from lab.corpus_transfer import role_key

HASHES = {'canonical_index.npz': '4cb9e632f068879e7394d4cc8299835bd6b46b7753f82626f83977c91484fc24',
          'dataset.h5': '149f6aac17aff2e33750b4e1b6cebd3cef1c39d47ae49a3a7ed77315cb7838a7'}


def key_role(key):
    parts = str(key).split('|')
    if len(parts) != 2:
        raise ValueError('unsupported canonical role encoding')
    return role_key([ast.literal_eval(p) for p in parts])


def load(assets):
    assets = Path(assets)
    hashes = {name: hashlib.sha256((assets/name).read_bytes()).hexdigest() for name in HASHES}
    if hashes != HASHES:
        raise ValueError('joint donor asset hash differs')
    with np.load(assets/'canonical_index.npz', allow_pickle=False) as data:
        d = {k: data[k].copy() for k in ('X', 'M', 'L', 'T', 'keys', 'maps', 'map_len', 'topo_list')}
    with h5py.File(assets/'dataset.h5') as data:
        all_entries = data['entries'][:]
        pool = data['bounded_params'][:]
    rows = np.flatnonzero(all_entries['size'] == 3)
    entries = all_entries[rows]
    roles = [key_role(k) for k in d['keys']]
    if len(set(roles)) != len(roles) or d['X'].shape != d['M'].shape:
        raise ValueError('ambiguous canonical roles')
    if len(entries) != len(d['X']) or not np.array_equal(entries['loss'].astype('f4'), d['L']):
        raise ValueError('canonical row/loss identity differs')
    topology = np.array([x.decode() for x in entries['topology_string']])
    if not np.array_equal(topology, d['topo_list'][d['T']]):
        raise ValueError('canonical topology rows differ')
    raw = np.zeros_like(d['X'], dtype=np.float64)
    for i, entry in enumerate(entries):
        n, offset = int(entry['param_length']), int(entry['param_offset'])
        indices = d['maps'][d['T'][i], :n]
        values = pool[offset:offset+n]
        if n != d['map_len'][d['T'][i]] or len(set(indices)) != n:
            raise ValueError('canonical row mapping differs')
        if not np.array_equal(d['M'][i], np.isin(np.arange(len(roles)), indices)):
            raise ValueError('canonical role mask differs')
        if not np.array_equal(values.astype('f4'), d['X'][i, indices]) or not np.isfinite(values).all():
            raise ValueError('canonical parameters differ from actual endpoint')
        raw[i, indices] = values
    ancestry = {e['unique_hash']: e for e in all_entries}
    if len(ancestry) != len(all_entries):
        raise ValueError('duplicate donor hash')
    for e in all_entries:
        parent = e['initialized_from']
        if parent and (parent not in ancestry or ancestry[parent]['topology_string'] != e['topology_string']):
            raise ValueError('unresolved or cross-topology lineage requires grouping audit')
    return dict(values=raw, mask=d['M'], roles=roles, entries=entries, rows=rows,
                topology=topology, hashes=hashes)


def diverse(indices, values, count):
    """First index is best; subsequent indices maximize nearest selected distance."""
    selected = [int(indices[0])]
    while len(selected) < min(count, len(indices)):
        available = [int(i) for i in indices if i not in selected]
        distances = [min(float(np.mean((values[i]-values[j])**2)) for j in selected)
                     for i in available]
        selected.append(available[int(np.argmax(distances))])
    return selected


def generate(bank, topology, bounds, target_roles, seed, excluded=()):
    bounds = np.asarray(bounds, dtype=float)
    roles = [role_key(p) for p in target_roles]
    if bounds.shape != (2, len(roles)) or not np.isfinite(bounds).all() or np.any(bounds[1] <= bounds[0]):
        raise ValueError('invalid public bounds')
    if len(set(roles)) != len(roles):
        raise ValueError('ambiguous target roles')
    exclusions = set(excluded) | {topology}
    if not all(isinstance(t, str) for t in exclusions):
        raise ValueError('invalid donor exclusions')
    if topology in set(bank['topology']):
        raise ValueError('target overlaps donor corpus')
    eligible = sorted(t for t in set(bank['topology']) if len(t) == len(topology) and t not in exclusions)
    if not eligible:
        raise ValueError('no eligible donor group')
    groups = sorted(eligible, key=lambda t: (sum(a != b for a,b in zip(t, topology)), t))[:64]
    indices = {r:i for i,r in enumerate(bank['roles'])}
    mapping = np.array([indices.get(r, -1) for r in roles])
    unit = np.zeros((len(bank['entries']), len(roles)))
    mask = np.zeros_like(unit, dtype=bool)
    for j,k in enumerate(mapping):
        if k >= 0:
            mask[:,j] = bank['mask'][:,k]
            unit[:,j] = (bank['values'][:,k]-bounds[0,j])/(bounds[1,j]-bounds[0,j])
    if np.any((unit[mask] < -2e-12) | (unit[mask] > 1+2e-12)):
        raise ValueError('mapped donor exceeds audited target physical bounds')
    unit = np.clip(unit, 0., 1.)
    retained = []
    for group in groups:
        ids = np.flatnonzero(bank['topology'] == group)
        ids = sorted(ids, key=lambda i: (float(bank['entries'][i]['loss']), bank['entries'][i]['unique_hash']))
        ids = np.array(ids[:max(1, (len(ids)+1)//2)])
        if not mask[ids].any():
            raise ValueError('eligible donor group has no matched roles')
        # Presence is fixed within a topology; use only its matched target roles.
        common = mask[ids[0]]
        if not np.all(mask[ids] == common):
            raise ValueError('within-group role masks differ')
        retained.append(diverse(ids, unit[:,common], 4))
    distances = np.array([sum(a != b for a,b in zip(t,topology)) for t in groups])
    weights = np.exp(-(distances-distances.min())/2.)
    weights /= weights.sum()
    rng = np.random.default_rng(seed)
    units = rng.uniform(size=(1024, len(roles)))
    source_rows = np.full(1024, -1, dtype=np.int64)
    source_groups = np.full(1024, '', dtype=bank['topology'].dtype)
    source_hashes = np.full(1024, '', dtype='U24')
    matched = np.zeros_like(units, dtype=bool)
    for i, group_id in enumerate(rng.choice(len(groups), size=768, p=weights)):
        donor = int(rng.choice(retained[group_id]))
        m = mask[donor]
        units[i,m] = unit[donor,m]
        source_rows[i] = bank['rows'][donor]
        source_groups[i] = groups[group_id]
        source_hashes[i] = bank['entries'][donor]['unique_hash'].decode()
        matched[i] = m
    clipped = np.clip(units, 1e-6, 1-1e-6)
    candidates = np.log(clipped/(1-clipped))
    jitter = np.zeros_like(candidates)
    jitter[:512] = .15*rng.normal(size=(512, len(roles)))
    jitter[512:768] = .4*rng.normal(size=(256, len(roles)))
    candidates += jitter
    arrays = dict(candidates=candidates, unit_before_jitter=units, jitter=jitter,
                  source_rows=source_rows, source_groups=source_groups,
                  source_hashes=source_hashes, matched=matched, target_mapping=mapping,
                  eligible_groups=np.array(groups), group_weights=weights,
                  retained_rows=np.array([bank['rows'][i] for g in retained for i in g]),
                  bounds=bounds)
    audit = dict(asset_hashes=bank['hashes'], groups=len(groups), exclusions=sorted(exclusions),
                 exact_target_disjoint=True, declared_lineage_closure=True,
                 canonical_graph_equivalence_verified=False,
                 scope='size3 exact-topology groups plus declared same-topology lineage; known exclusions only')
    return candidates, arrays, audit
