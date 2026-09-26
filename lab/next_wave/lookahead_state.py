"""Per-chain Lookahead state and buffered, actual-call evidence; no Objective calls."""
import numpy as np
from lab.public_reference.screen_audit import retain


class State:
    def __init__(self, directory, row):
        self.directory = directory
        self.record = row['lookahead_audit'] = dict(chunks=[], events=[], finished=False,
            waves=0, interpolated_slots=0, evaluated_after_event=0)
        self.anchor = self.count = self.expected = None
        self.pending = False
        self.buffers = {}
        self.sequence = 0
        self.evaluation_counts = None
        self.evaluation_times = None
        self.last = self.incumbent = None
        self.best_loss = np.inf

    def save(self, kind, **values):
        if self.record['finished']:
            raise ValueError('Lookahead audit already closed')
        frame = {k: np.asarray(v).copy() for k, v in values.items()}
        frame['sequence'] = np.asarray(self.sequence)
        self.sequence += 1
        self.buffers.setdefault(kind, []).append(frame)
        if len(self.buffers[kind]) >= 64:
            self.flush(kind)

    def flush(self, kind):
        frames = self.buffers.get(kind, [])
        if not frames:
            return
        values = {k: np.stack([f[k] for f in frames]) for k in frames[0]}
        index = len(self.record['chunks'])
        item = retain(self.directory/f'lookahead-{index:05d}.npz', values)
        self.record['chunks'].append(dict(kind=kind, **item))
        self.buffers[kind] = []

    def evaluated(self, step, obj, x, m, v, age, loss, grad, feasible, penalty):
        x = np.asarray(x)
        if self.anchor is None:
            if step != 1 or len(x) != 16 or not np.isfinite(x).all():
                raise ValueError('invalid Lookahead initialization')
            self.anchor, self.count = x.copy(), np.zeros(16, dtype=np.int64)
        if self.expected is not None:
            np.testing.assert_array_equal(x, self.expected,
                err_msg='evaluated coordinates differ from Lookahead/event handoff')
        before, after = self.evaluation_counts
        if not 0 <= after-before <= 16:
            raise ValueError('invalid Lookahead gradient call count')
        if after > before:
            self.last = {k: np.asarray(value).copy() for k, value in dict(step=step,
                x=x, m=m, v=v, age=age, anchor=self.anchor, count=self.count,
                loss=loss, grad=grad, feasible=feasible, penalty=penalty,
                eval_before=before, eval_after=after, logged_seconds=self.evaluation_times).items()}
            valid = (np.asarray(feasible) & np.isfinite(loss) & (np.arange(16) < after-before)
                     & (self.evaluation_times <= 14400))
            if valid.any():
                best = int(np.argmin(np.where(valid, loss, np.inf)))
                if np.asarray(loss)[best] < self.best_loss:
                    self.best_loss = float(np.asarray(loss)[best])
                    self.incumbent = {k: v.copy() for k, v in self.last.items()}
                    self.incumbent['slot'] = np.asarray(best)
        if self.pending and after-before == 16:
            self.record['evaluated_after_event'] += 1
        if step <= 2 or step % 50 in (0, 1) or self.pending:
            self.save('evaluated', step=step, x=x, m=m, v=v, age=age,
                anchor=self.anchor, count=self.count, loss=loss, grad=grad,
                feasible=feasible, penalty=penalty, eval_before=before,
                eval_after=after, seconds=float(obj.time_elapsed))
        self.pending = False

    def advance(self, step, x, m, v, age):
        """Only coordinates change; the caller retains the exact Adam state."""
        if self.anchor is None or step != self.record['waves']+1:
            raise ValueError('Lookahead update order differs')
        fast = np.asarray(x)
        self.count += 1
        due = self.count == 5
        out = fast.copy()
        if due.any():
            before = self.anchor.copy()
            out[due] = self.anchor[due] + .5*(fast[due]-self.anchor[due])
            self.anchor[due] = out[due]
            self.save('interpolation', step=step, fast=fast, x=out,
                anchor_before=before, count_before=self.count, due=due,
                m=m, v=v, age=age)
            self.count[due] = 0
            self.record['interpolated_slots'] += int(due.sum())
            self.pending = True
        self.record['waves'] = int(step)
        return out

    def reset(self, reason, step, slots, x, m, v, age):
        slots = np.asarray(slots, dtype=np.int64)
        if (len(np.unique(slots)) != len(slots) or
                np.any((slots < 0) | (slots >= 16))):
            raise ValueError('invalid Lookahead reset slots')
        mask = np.isin(np.arange(16), slots)
        self.save('reset', step=step, x=x, anchor_before=self.anchor,
            count_before=self.count, mask=mask, m=m, v=v, age=age)
        self.anchor[slots] = np.asarray(x)[slots]
        self.count[slots] = 0
        self.record['events'].append(dict(reason=reason, step=int(step), slots=slots.tolist()))
        self.pending = True

    def end_wave(self, x):
        self.expected = np.asarray(x).copy()

    def finish(self):
        if self.record['finished']:
            return
        for kind in tuple(self.buffers):
            self.flush(kind)
        for name, values in (('last_evaluated', self.last), ('incumbent', self.incumbent)):
            if values is not None:
                self.record[name] = retain(self.directory/f'lookahead-{name}.npz', values)
        self.record['finished'] = True
