#!/usr/bin/env python3
"""Arcade trailer sound: a synthesized synthwave bed plus game SFX on picture events, voice on top (ducked bed).
Everything is synthesized here; nothing is sampled or downloaded.  usage: CUT=full|method arcade_audio.py OUT.wav"""
import os, sys, json
sys.path.insert(0, 'studio')
import numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
import arcade_script as S
import arcade_beats as Bt

SR = 48000; TOTAL = S.TOTAL; N = int(TOTAL * SR) + SR
bed = np.zeros((N, 2)); fx = np.zeros((N, 2)); rng = np.random.default_rng(21)
def midi(m): return 440.0 * 2 ** ((m - 69) / 12)
def env(n, a, d): tt = np.arange(n) / SR; return (1 - np.exp(-tt / a)) * np.exp(-tt / d)
def put(buf, t0, sig, g, pan=0.0):
    i0 = int(t0 * SR)
    if i0 < 0 or i0 >= N: return
    sig = sig[:N - i0]
    buf[i0:i0 + len(sig), 0] += sig * g * np.sqrt(0.5 * (1 - pan)); buf[i0:i0 + len(sig), 1] += sig * g * np.sqrt(0.5 * (1 + pan))
def tone(f, dur, a=0.002, d=0.2, kind='sine'):
    n = int(dur * SR); tt = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(np.broadcast_to(f, (n,))) / SR
    w = np.sin(ph) if kind == 'sine' else np.sign(np.sin(ph)) * 0.6 if kind == 'square' else (2 * ((ph / (2 * np.pi)) % 1) - 1) * 0.6
    return w * env(n, a, d)
def noise(dur, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), rng.standard_normal(int(dur * SR)))
def span(b): return Bt.beat_span(b) or (None, None)

# ---------------------------------------------------------------- bed: 112 bpm, Am - F - C - G, starts when the balls drop
BPM = 112; Q = 60 / BPM; s16 = Q / 4
d0 = span('drop')[0]; e0 = span('end')[0]
prog = [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [55, 60, 64]), (55, [55, 59, 62])]
t = d0; k = 0
while t < e0:
    root, chord = prog[(k // 16) % 4]
    note = root - 24 + [0, 12, 7, 12][k % 4]
    put(bed, t, sosfilt(butter(2, 900, 'low', fs=SR, output='sos'), tone(midi(note), 0.2, d=0.09, kind='saw')), 0.35)
    if k % 4 == 0: put(bed, t, tone(np.linspace(110, 40, int(0.25 * SR)), 0.25, d=0.12), 0.5)                     # kick
    if k % 4 == 2: put(bed, t, noise(0.05, 6000, 14000) * env(int(0.05 * SR), 0.0005, 0.012), 0.12, pan=0.3)  # hat
    if k % 16 == 0:
        for j, m in enumerate(chord):
            put(bed, t, sosfilt(butter(2, 2200, 'low', fs=SR, output='sos'), tone(midi(m + 12), 16 * s16, a=0.4, d=2.5, kind='saw')), 0.06, pan=-0.5 + j * 0.5)
    t += s16; k += 1
for j, m in enumerate([45, 57, 64, 69, 72]):                                                                      # end chord
    put(bed, e0, tone(midi(m), 6.0, a=0.05, d=2.2), 0.09, pan=-0.4 + 0.2 * j)
o1 = span('open')[1]
for j, m in enumerate([45, 52, 60]): put(bed, 0.2, tone(midi(m), o1, a=1.5, d=6.0), 0.05, pan=-0.3 + 0.3 * j)   # cold-open drone

# ---------------------------------------------------------------- sfx on picture events
def ev_open():
    v0b = S.cue_start('v0b')
    put(fx, 0.3 + 0.5, noise(0.25, 200, 2000) * env(int(0.25 * SR), 0.001, 0.05), 0.3)                         # ball lands
    put(fx, 0.8, noise(3.2, 150, 700) * np.hanning(int(3.2 * SR)), 0.08)                                           # rolling
    put(fx, v0b - 2.4, noise(0.4, 600, 6000) * np.linspace(0, 1, int(0.4 * SR)) ** 2, 0.15)                      # card whoosh
    put(fx, v0b - 2.3, tone(np.linspace(90, 38, int(0.6 * SR)), 0.6, d=0.25), 0.7)                               # card hit
def ev_drop():
    land = Bt.timing(); pent = [69, 72, 74, 76, 79, 81, 84]
    for i, tl in enumerate(land):
        put(fx, d0 + tl + 0.55, tone(midi(pent[i % 7] + 12), 0.12, d=0.03), 0.05, pan=rng.uniform(-0.8, 0.8))
def ev_audition():
    a0, a1 = span('audition')
    for r, f in enumerate(Bt.CUTS):
        t0 = a0 + f * (a1 - a0)
        put(fx, t0, tone(np.linspace(midi(76 - 5 * r), midi(52 - 5 * r), int(0.45 * SR)), 0.45, d=0.2, kind='square'), 0.12)
        for j in range(6): put(fx, t0 + 0.06 * j, tone(midi(64 - 2 * j), 0.05, d=0.02, kind='square'), 0.05, pan=(-1) ** j * 0.4)
def ev_commit():
    c0, c1 = span('commit'); tc = c0 + 0.38 * (c1 - c0)
    put(fx, tc - 0.1, tone(np.linspace(300, 50, int(0.9 * SR)), 0.9, d=0.4, kind='saw'), 0.15)                  # lights out
    for j, m in enumerate((84, 88, 91)): put(fx, tc + 0.15 + 0.07 * j, tone(midi(m), 1.0, d=0.35), 0.10)          # fresh momentum
def ev_split():
    s0, s1 = span('split')
    put(fx, s0 + 1.6, noise(0.5, 2000, 12000) * env(int(0.5 * SR), 0.001, 0.12), 0.3)                            # split zap
    put(fx, s0 + 1.6, tone(np.linspace(1800, 300, int(0.3 * SR)), 0.3, d=0.1, kind='square'), 0.08)
    tb = S.cue_start('v4b') + 0.3
    put(fx, tb, tone(midi(83), 0.09, d=0.2, kind='square'), 0.1); put(fx, tb + 0.08, tone(midi(88), 0.5, d=0.18, kind='square'), 0.1)  # coin
    for n in range(int((s1 - s0 - 1.6) / 0.55)):                                                                   # leader hops
        put(fx, s0 + 1.6 + 0.55 * (n + 1), tone(midi(76), 0.06, d=0.02), 0.06, pan=0.3)
def ev_speed():
    p0, p1 = span('speed')
    if p0 is None: return
    for j in range(12): put(fx, p0 + 0.6 + j * 0.075, tone(midi(60 + 2 * j), 0.1, d=0.05, kind='square'), 0.07)    # power-up arpeggio
    put(fx, p0 + 1.5, noise(1.2, 300, 9000) * env(int(1.2 * SR), 0.01, 0.4), 0.25)
def ev_worlds():
    w0, w1 = span('worlds')
    if w0 is None: return
    scale = [60, 62, 64, 67, 69]
    for k in range(26): put(fx, w0 + 0.9 + 0.17 * k + 0.45, tone(midi(scale[k % 5] + 12 * (1 + k // 10)), 0.15, d=0.05), 0.07, pan=-0.6 + 1.2 * (k % 7) / 6)
def ev_end():
    put(fx, e0, tone(np.linspace(80, 36, int(1.2 * SR)), 1.2, d=0.5), 0.6)
for f in (ev_open, ev_drop, ev_audition, ev_commit, ev_split, ev_speed, ev_worlds, ev_end): f()

# ---------------------------------------------------------------- mix: room, voice on top, bed ducked under it
ir = np.arange(int(1.2 * SR)) / SR
irs = np.stack([rng.standard_normal(len(ir)) * np.exp(-ir * 4.0) for _ in range(2)], 1); irs /= np.sqrt((irs ** 2).sum(0))
def room(x, g): return x + g * np.stack([fftconvolve(x[:, k], irs[:, k])[:N] for k in range(2)], 1)
bed, fx = room(bed, 0.25), room(fx, 0.18)
v = np.zeros(N); meta = S.vo_meta()
for cid, (t0, dur) in S.CUE_T.items():
    if cid not in meta: continue
    x, sr = sf.read(meta[cid].get('fast', meta[cid]['file'])); x = x if x.ndim == 1 else x.mean(1)
    x = resample_poly(x, SR, sr) if sr != SR else x
    i0 = int(t0 * SR); v[i0:i0 + len(x)] += x[:N - i0]
meter = pyln.Meter(SR)
if np.abs(v).max() > 0:
    v *= 10 ** ((-17 - meter.integrated_loudness(np.stack([v, v], 1))) / 20)
act = np.convolve((np.abs(v) > 1e-3).astype(float), np.ones(int(0.4 * SR)) / (0.4 * SR), 'same')
duck = 10 ** (-10 * np.clip(act * 3, 0, 1) / 20)
fade = np.clip(np.arange(N) / SR / 0.3, 0, 1) * np.clip((TOTAL - np.arange(N) / SR) / 1.5, 0, 1)
mix = (bed * 0.55 * duck[:, None] + fx * (0.5 + 0.5 * duck)[:, None] + v[:, None]) * fade[:, None]
mix = mix[:int(TOTAL * SR)]
mix *= 10 ** ((-15.0 - meter.integrated_loudness(mix)) / 20); mix *= min(1.0, 0.89 / np.abs(mix).max())
sf.write(sys.argv[1], mix.astype(np.float32), SR, subtype='PCM_24')
print(sys.argv[1], round(TOTAL, 2), 's', 'LUFS', round(meter.integrated_loudness(mix), 1), 'voice cues', sum(c in meta for c in S.CUE_T))
