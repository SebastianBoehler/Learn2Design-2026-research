"""EXP121 fixed arms, seeds and allocated-time ceiling."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RUN_DIR = ROOT/'run_data/exp121'
PREFIX = 'exp121-probe-allocation-'
ZIP_PATH = ROOT/'run_data/exp112/draft-package-87cacf80.zip'
ZIP_SHA = 'b2b3baf3e7acf3d6f87e3bcfd4138cd0b0526bfdfb47dc63d581039f202ff35c'
PACKAGES = ('jax[cuda13]==0.9.0.1','dfbench[cuda13]==0.3.3',
    'differometor==0.0.5','optax==0.2.8','numpy==2.4.6','h5py==3.16.0')
PUBLIC = {3:(891065062,929044270),8:(842892044,1072187562),10:(2139912011,1732111275)}
NOMINAL = 14400
LIMIT = 172500


def case(method, topology, seconds=14400, optimizer=130101):
    if method not in ('N','S','R','C','U') or topology in range(1000001,1000006):
        raise ValueError('unregistered method or reserved seed')
    return dict(method=method,topology_seed=topology,optimizer_seed=optimizer,
                proposal_seed=optimizer,stop_seconds=seconds)


def assignments(index, branch='candidate'):
    if branch not in ('candidate','reference') or not 0 <= index < 15:
        raise ValueError('unregistered block')
    if index < 6:
        methods = (('R','C','U'),('U','R','C'))
        duration = 600 if index < 3 else 2700
        offset = index % 3
        return {lane:case(methods[0 if index<3 else position][offset],
            PUBLIC[public][0],duration,PUBLIC[public][1])
            for position,(lane,public) in enumerate((('a',8),('b',10)))}
    if index in (6,7):
        methods = ('N','R') if index==6 else ('R','S')
        return {lane:case(method,PUBLIC[3][0],optimizer=PUBLIC[3][1])
                for lane,method in zip(('a','b'),methods,strict=True)}
    primary = {8:('C','R',401),9:('N','S',401),10:('R','C',402),
               11:('S','N',402),12:('C','R',403),13:('R','C',404),14:('R','C',401)}
    reference = {8:('R','N',401),9:('R','S',401),10:('N','R',402),
                 11:('S','R',402),12:('R','N',403),13:('S','R',404),14:('R','S',401)}
    first,second,topology = (primary if branch=='candidate' else reference)[index]
    return {lane:case(method,topology,optimizer=130102 if index==14 else 130101)
            for lane,method in zip(('a','b'),(first,second),strict=True)}
