"""Bounded buffers retain every real post-initialization evaluation and gradient."""
import json
import math
import numpy as np
from lab.public_reference.screen_audit import retain


def clean(value):
    if isinstance(value,np.ndarray):return clean(value.tolist())
    if isinstance(value,np.generic):return clean(value.item())
    if isinstance(value,float) and not math.isfinite(value):return None
    if isinstance(value,dict):return {k:clean(v) for k,v in value.items()}
    if isinstance(value,(list,tuple)):return [clean(x) for x in value]
    return value


class Recorder:
    def __init__(self,directory):
        self.directory=directory;self.events=(directory/'events.jsonl').open('x');self.buffers=[];self.shards=[];self.rows=0
    def record(self,event,clock_seconds,**data):
        self.events.write(json.dumps(clean(dict(event=event,seconds=clock_seconds,**data)),allow_nan=False)+'\n');self.events.flush()
    def evaluation(self,points,loss,grad,feasible,penalty,seconds,requested,request_id):
        n=len(points);g=np.full_like(points,np.nan) if grad is None else grad
        self.buffers.append(dict(points=points.copy(),loss=loss.copy(),grad=g.copy(),feasible=feasible.copy(),penalty=penalty.copy(),
            seconds=np.full(n,seconds),gradient_call=np.full(n,grad is not None),
            requested=np.arange(n)<requested,request_id=np.full(n,request_id,dtype=np.int64)))
        self.rows+=n
        if self.rows>=2048:self.flush()
    def flush(self):
        if not self.buffers:return
        arrays={k:np.concatenate([b[k] for b in self.buffers]) for k in self.buffers[0]}
        self.shards.append(retain(self.directory/f'evaluations-{len(self.shards):04d}.npz',arrays))
        self.buffers=[];self.rows=0
    def close(self):
        self.flush();self.events.close()
