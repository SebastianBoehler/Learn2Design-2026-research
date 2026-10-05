"""Strict public dataset transplants; no inherited optimization loop."""
from pathlib import Path
import h5py
import numpy as np


def key(pair):
    return f'{repr(pair[0])}|{repr(pair[1])}'


class Donors:
    def __init__(self, directory):
        directory = Path(directory)
        self.h5 = h5py.File(directory/'dataset.h5','r')
        self.entries = self.h5['entries']
        self.topologies = np.asarray([s.decode() for s in self.entries['topology_string'][:]])
        losses = self.entries['loss'][:]
        best = {}
        for i in np.argsort(losses,kind='stable'):
            best.setdefault(self.topologies[i],int(i))
        self.best = best
        with np.load(directory/'canonical_index.npz',allow_pickle=True) as index:
            keys = index['keys']; maps = index['maps']; lengths = index['map_len']
            self.keys = {str(t):[str(keys[int(k)]) for k in maps[i,:lengths[i]]]
                         for i,t in enumerate(index['topo_list'])}

    def starts(self, spec, pairs, bounds, count=128):
        topology = spec['params']['topology']
        candidates = [t for t in self.best if len(t)==len(topology)]
        candidates.sort(key=lambda t:(sum(a!=b for a,b in zip(t,topology)),
                                       float(self.entries[self.best[t]]['loss']),t))
        if len(candidates)<count: raise ValueError('public donor pool is too small')
        lower,upper = np.asarray(bounds,dtype=float)
        target = [key(pair) for pair in pairs]
        result = []
        for topo in candidates[:count]:
            row = self.entries[self.best[topo]]
            offset,length = int(row['param_offset']),int(row['param_length'])
            values = np.asarray(self.h5['bounded_params'][offset:offset+length])
            source = dict(zip(self.keys[topo],values))
            sibling = {}
            for name,value in source.items(): sibling.setdefault(name.split('|')[1],[]).append(value)
            x = []
            for i,name in enumerate(target):
                if name in source: value = source[name]
                else:
                    pool = sibling.get(name.split('|')[1])
                    # Declared dataset imputation, never an evaluation or hidden baseline.
                    value = np.median(pool) if pool else (lower[i]+upper[i])/2
                x.append(np.clip(value,lower[i],upper[i]))
            result.append(x)
        return np.asarray(result),candidates[:count]

    def close(self):
        self.h5.close()
