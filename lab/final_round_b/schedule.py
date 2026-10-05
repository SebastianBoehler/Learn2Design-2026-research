"""Fixed breadth/depth allocation on the charged post-screen clock."""
import math
import numpy as np


class Schedule:
    def __init__(self, screen_end, horizon):
        if not math.isfinite(screen_end) or not screen_end < horizon:
            raise ValueError('B screen exhausted its controller horizon')
        self.screen_end, self.horizon = float(screen_end), float(horizon)
        self.last = float(screen_end)
        self.epoch = 0
        self.active = np.arange(16)
        self.protected = np.array([], np.int64)
        self.reserve = np.array([], np.int64)
        self.epochs_entered = [0]
        self.events = []

    def advance(self, elapsed, state):
        elapsed = float(elapsed)
        if not math.isfinite(elapsed) or elapsed < self.last:
            raise ValueError('B clock is nonmonotone')
        state.active_seconds[self.active] += elapsed - self.last
        self.last = elapsed
        fraction = (elapsed - self.screen_end) / (self.horizon - self.screen_end)
        target = min(7, int(fraction * 8))
        if target > self.epoch + 1:
            raise RuntimeError('B crossed multiple allocation boundaries without exposure')
        if target <= self.epoch or elapsed >= self.horizon:
            return
        self.epoch = target
        if target == 1:
            self.active = np.arange(16, 32)
        else:
            if target == 2:
                ids = np.arange(32)
                self.protected = np.lexsort((ids, state.best_loss))[:8]
                self.reserve = ids[~np.isin(ids, self.protected)]
            bank = (target - 2) % 3
            self.active = np.concatenate((self.protected, self.reserve[bank*8:(bank+1)*8]))
        boundary = self.screen_end + target * (self.horizon - self.screen_end) / 8
        self.epochs_entered.append(target)
        self.events.append(dict(epoch=target, seconds=elapsed, boundary_seconds=boundary,
            overshoot_seconds=elapsed-boundary, active_ids=self.active.tolist(),
            protected_ids=self.protected.tolist()))

    def record(self):
        return dict(screen_end=self.screen_end, horizon=self.horizon, last=self.last,
            epoch=self.epoch, active=self.active.tolist(), protected=self.protected.tolist(),
            reserve=self.reserve.tolist(), epochs_entered=self.epochs_entered, events=self.events)

    @classmethod
    def restore(cls, record):
        result = cls(record['screen_end'], record['horizon'])
        for key, value in record.items():
            setattr(result, key, np.asarray(value, dtype=np.int64)
                    if key in ('active', 'protected', 'reserve') else value)
        if len(result.active) != 16 or len(set(result.active)) != 16:
            raise ValueError('B checkpoint has invalid active IDs')
        return result
