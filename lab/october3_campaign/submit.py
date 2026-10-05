"""Reuse the held-submit lifecycle, returning only after durable verified release."""
import os
from pathlib import Path

from lab.campaigns.slurm_controller import SlurmController,DuplicateSubmission,ControllerBusy
from lab.campaigns.slurm_scheduler import SubprocessSlurmScheduler
from .contract import location, read, save


class AdmissionController(SlurmController):
    """Terminal observation belongs to allocated managers and later exact-ID audits."""

    def _finish(self, spec, job_id):
        # All inherited nonce, held inspection, readback and release gates ran first.
        identity = spec.identity(job_id)
        if read(spec.campaign_dir/'identity.json') != identity:
            raise ValueError('released allocation identity readback differs')
        path=spec.campaign_dir/'accepted.json'
        expected=dict(status='released',**identity)
        if path.exists():
            if read(path)!=expected:
                raise ValueError('existing acceptance identity differs')
        else:
            save(path,expected)
        return job_id


def admit(root, kind, specs, *, scheduler=None):
    spec = specs[kind]
    controller = AdmissionController(scheduler or SubprocessSlurmScheduler(),
        control_root=Path(os.environ['WORK'])/'.learn2design/slurm-controller')
    batch = (Path(root)/location(kind)/'control/job.sbatch').read_bytes()
    # A CPU-only manager must not propagate its empty CUDA mask into GPU jobs.
    mask = os.environ.pop('CUDA_VISIBLE_DEVICES',None)
    try:
        try:
            return controller.run(spec,batch)
        except (DuplicateSubmission,ControllerBusy):
            raise
        except Exception as error:
            if not (spec.campaign_dir/'attempt.json').exists():
                raise
            save(spec.campaign_dir/'admission-error.json',dict(
                error=f'{type(error).__name__}: {error}',automatic_resubmission=False))
            # Once an attempt exists, reconciliation may only recover the same nonce.
            result=controller.recover(spec,batch)
            return result.job_id if hasattr(result,'job_id') else result
    finally:
        if mask is not None:
            os.environ['CUDA_VISIBLE_DEVICES'] = mask
