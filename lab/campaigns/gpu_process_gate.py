"""Reject GPU-owning orchestration/probe processes before scientific workers."""
import subprocess


def require_gpu_free_processes(pids):
    output = subprocess.check_output(['nvidia-smi', '--query-compute-apps=pid',
        '--format=csv,noheader,nounits'], text=True, timeout=20)
    active = set(output.split())
    if any(str(pid) in active for pid in pids):
        raise RuntimeError('orchestration or exited probe still owns GPU memory')
    return {'checked_pids': list(pids), 'gpu_context_absent': True}
