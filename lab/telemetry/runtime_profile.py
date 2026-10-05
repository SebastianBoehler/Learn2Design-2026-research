"""Explicit future-run phase timings and exact-device GPU samples."""
import math
import subprocess
import time


class RuntimeProfile:
    """Measured calls run once. Callers label startup separately from warmed work.

    synchronize(result) must wait for every asynchronous output. Timings include
    this wait; they are elapsed phase costs, not GPU kernel times. Do not nest
    calls. Persistence and sampling must remain inside the campaign's clock.
    """
    def __init__(self):
        self.phases = []
        self.gpu_samples = []
        self.observer_seconds = 0.
        self._active = False

    def measure(self, phase, operation, *, synchronize):
        if self._active or not isinstance(phase, str) or not phase:
            raise ValueError('nonempty, nonnested phase required')
        self._active = True
        start, cpu = time.perf_counter(), time.process_time()
        status = 'failed'
        try:
            result = operation()
            synchronize(result)
            status = 'completed'
            return result
        finally:
            end, cpu_end = time.perf_counter(), time.process_time()
            self.phases.append(dict(phase=phase, status=status,
                elapsed_seconds=end-start, process_cpu_seconds=cpu_end-cpu))
            self.observer_seconds += time.perf_counter()-end
            self._active = False

    def sample_gpu(self, gpu_uuid, *, scored_seconds):
        """Sample only the allocated device's UUID, never a guessed NVML ordinal."""
        if not isinstance(gpu_uuid, str) or not gpu_uuid.startswith('GPU-'):
            raise ValueError('allocated GPU UUID required')
        if scored_seconds < 0 or not math.isfinite(scored_seconds):
            raise ValueError('finite scored seconds required')
        start = time.perf_counter()
        try:
            result = subprocess.run(['nvidia-smi', '--id='+gpu_uuid,
                '--query-gpu=uuid,utilization.gpu,memory.used,memory.total',
                '--format=csv,noheader,nounits'], check=True, capture_output=True,
                text=True, timeout=5)
            values = result.stdout.strip().split(',')
            if len(values) != 4 or values[0].strip() != gpu_uuid:
                raise ValueError('GPU sample identity or schema differs')
            utilization, used, total = [float(v.strip()) for v in values[1:]]
            if not (0 <= utilization <= 100 and 0 <= used <= total and total > 0):
                raise ValueError('invalid GPU sample')
            row = dict(gpu_uuid=gpu_uuid, scored_seconds=scored_seconds,
                utilization_percent=utilization, memory_used_mib=used, memory_total_mib=total)
            self.gpu_samples.append(row)
            return row
        finally:
            self.observer_seconds += time.perf_counter()-start

    def report(self):
        return dict(phases=self.phases.copy(), gpu_samples=self.gpu_samples.copy(),
            observer_seconds=self.observer_seconds,
            semantics='synchronized elapsed phases; CPU is process time; GPU samples are sparse',
            objective_calls_added=0)
