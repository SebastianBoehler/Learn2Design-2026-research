"""Exact attributed native initialization; replace only its subsequent search."""
import ast
import hashlib
import json
from types import ModuleType
import numpy as np
from lab.reset_age.patch import source_text,fork_identity
from lab.public_reference.screen_audit import retain

ORIGINAL_SHA='54feb6fd8c3227ac9cd36fa03493ba147f219163fb17cfeea929e29670c942f3'
ANCHOR='\n        m = jnp.zeros_like(X)\n'


def initializer_source(path):
    original=path.read_text()
    if hashlib.sha256(original.encode()).hexdigest()!=ORIGINAL_SHA:raise ValueError('native initialization source differs')
    text=source_text(original,False);lines=text.splitlines(keepends=True)
    klass=next(n for n in ast.parse(text).body if isinstance(n,ast.ClassDef) and n.name=='ParallelAdamSubmission')
    func=next(n for n in klass.body if isinstance(n,ast.FunctionDef) and n.name=='optimize')
    body=''.join(lines[func.lineno-1:func.end_lineno])
    if body.count(ANCHOR)!=1:raise ValueError('initialization anchor not unique')
    prefix=body[:body.index(ANCHOR)]
    replacement=prefix.rstrip('\n')+'\n        return np.asarray(X), np.asarray(C), np.asarray(merits)\n'
    return ''.join(lines[:func.lineno-1])+replacement+''.join(lines[func.end_lineno:])


def load(path):
    text=initializer_source(path);module=ModuleType('architecture_native_initializer');module.__file__=str(path)
    exec(compile(text,str(path)+':initializer','exec'),module.__dict__)
    module.source_fork=dict(parent_native=fork_identity(path,False),initializer_sha256=hashlib.sha256(text.encode()).hexdigest())
    return module


def build(path,directory,row):
    module=load(path);alg=module.ParallelAdamSubmission(chunk_size=4,screen_chunk=8)
    if (alg.n_chains,alg.screen_pool,alg.screen_diverse)!=(16,1024,64) or alg._resume_from:
        raise ValueError('native initialization configuration differs')
    row['initialization_source']=module.source_fork
    screen=alg._screen_once
    def observed(obj,*args,**kwargs):
        before=len(obj.loss_history);out=screen(obj,*args,**kwargs)
        if len(out)!=3:raise ValueError('screen fingerprints missing')
        c,m,fp=out
        losses=np.concatenate([np.asarray(x).reshape(-1) for x in obj.loss_history[before:]])
        feasible=np.concatenate([np.asarray(x).reshape(-1) for x in obj.is_feasible_history[before:]])
        if len(c)!=1024 or len(losses)!=1024:raise ValueError('incomplete native screen')
        row['initial_screen']=retain(directory/'initial-screen.npz',dict(candidates=np.asarray(c),merits=np.asarray(m),
            fingerprints=np.asarray(fp),losses=losses,feasible=feasible))
        return out
    alg._screen_once=observed
    return alg,module


def controls(root):
    from .protocol import BASELINE_SOURCE
    value=json.loads((root/'repo/lab/architecture_search/prior.json').read_text())
    if value['source']!=BASELINE_SOURCE or set(value['cases'])!={'423','424'}:raise ValueError('native controls differ')
    return value['cases']


def matched(row,control):
    if row['identity']!=control['identity']:raise ValueError('base, seeds or diagnostic population differ')
    for key in ('initial_screen','selected_starts'):
        if row[key]['arrays']!=control[key]['arrays']:raise ValueError('native '+key+' differs')
    if row['initialization_source']['parent_native']!=control['algorithm_source']:raise ValueError('native fork differs')
