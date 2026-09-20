"""Small fixed-work gradient prefixes, identical observation in every method."""
import time
import numpy as np
from lab.public_reference.screen_audit import retain


def install(algorithm,output,row):
    original = type(algorithm.inner)._chunked_vg_aux
    samples = row['gradient_prefix'] = []
    calls = 0

    def observed(objective,candidates,*args,**kwargs):
        nonlocal calls
        calls += 1
        capture = calls<=2
        before = np.asarray(candidates).copy() if capture else None
        result = original(objective,candidates,*args,**kwargs)
        if capture:
            started = time.monotonic()
            arrays = dict(candidates=before,losses=np.asarray(result[0]),
                gradients=np.asarray(result[1]),feasible=np.asarray(result[2]),penalty=np.asarray(result[3]))
            record = retain(output.with_name(f'gradient-prefix-{calls}.npz'),arrays)
            record.update(call=calls,eval_count=int(objective.eval_count),
                seconds=float(objective.time_elapsed),observation_seconds=time.monotonic()-started)
            samples.append(record)
        return result

    type(algorithm.inner)._chunked_vg_aux = staticmethod(observed)
