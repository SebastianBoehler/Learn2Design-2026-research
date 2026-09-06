"""Deterministic allocation of four search slots from measured window progress."""
import numpy as np


def decision(best, previous):
    best, previous = np.asarray(best), np.asarray(previous)
    if not np.isfinite(best).all() or not np.isfinite(previous).all():
        return None
    gain = previous - best
    elite = int(np.argmin(best))
    improving = int(np.argmax(gain))
    protected = {elite, improving} if gain[improving] > 1e-6 else {elite}
    stalled = [i for i in range(len(best)) if i not in protected and gain[i] <= 1e-6]
    if not stalled:
        return None
    recipient = max(stalled, key=lambda i: (best[i], i))
    donor = improving if gain[improving] > 1e-6 else elite
    return {'donor': donor, 'recipient': recipient, 'elite': elite,
            'best': best.tolist(), 'previous': previous.tolist(), 'gain': gain.tolist()}
