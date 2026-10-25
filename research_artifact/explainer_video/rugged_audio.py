#!/usr/bin/env python3
"""Ruggedness dial sound (same recipe as approach_audio.py): a soft synthesized pad that changes chord with each beat, quiet UI sounds on picture
events, and the voice on top (pad ducked under it). Everything is synthesized here; nothing is sampled or downloaded.
usage: rugged_audio.py OUT.wav"""
import os, sys
sys.path.insert(0, 'studio')
import numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
import rg_script as S

SR = 48000; TOTAL = S.TOTAL; N = int(TOTAL * SR) + SR
bed = np.zeros((N, 2)); fx = np.zeros((N, 2)); rng = np.random.default_rng(31)
def midi(m): return 440.0 * 2 ** ((m - 69) / 12)
def env(n, a, d): tt = np.arange(n) / SR; return (1 - np.exp(-tt / a)) * np.exp(-tt / d)
def put(buf, t0, sig, g, pan=0.0):
    i0 = int(t0 * SR)
    if i0 < 0 or i0 >= N: return
    sig = sig[:N - i0]
    buf[i0:i0 + len(sig), 0] += sig * g * np.sqrt(0.5 * (1 - pan)); buf[i0:i0 + len(sig), 1] += sig * g * np.sqrt(0.5 * (1 + pan))
def tone(f, dur, a=0.002, d=0.2):
    n = int(dur * SR); return np.sin(2 * np.pi * np.cumsum(np.broadcast_to(f, (n,))) / SR) * env(n, a, d)
def pluck(m, d=0.25): return tone(midi(m), d * 4, d=d) + 0.3 * tone(midi(m) * 2, d * 4, d=d * 0.5)
def tick(f=2600): return tone(f, 0.03, a=0.0002, d=0.006)
def noise(dur, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), rng.standard_normal(int(dur * SR)))
def whoosh(dur): n = int(dur * SR); return noise(dur, 500, 5000) * np.sin(np.pi * np.arange(n) / n) ** 2
span = {b: (t0, t1) for b, t0, t1 in S.BEATS}

# ---------------------------------------------------------------- pad: one chord per beat (D major family, calm)
CHORDS = [[50, 57, 62, 66], [47, 54, 59, 62], [43, 50, 55, 59], [45, 52, 57, 61]]
for k, (b, t0, t1) in enumerate(S.BEATS):
    n = int((t1 - t0 + 1.6) * SR); tt = np.arange(n) / SR
    e = np.clip(tt / 1.2, 0, 1) * np.clip((t1 - t0 + 1.6 - tt) / 1.4, 0, 1)
    for j, m in enumerate(CHORDS[k % 4] if b != 'twist' else [50, 57, 62, 66, 69]):
        f = midi(m); s = sum(np.sin(2 * np.pi * f * h * (1 + dt) * tt) / h ** 2 for h in (1, 2, 3) for dt in (-0.0015, 0.0018))
        put(bed, t0 - 0.4, sosfilt(butter(2, 1800, 'low', fs=SR, output='sos'), s * e), 0.05, pan=-0.45 + 0.3 * j)

# ---------------------------------------------------------------- events: a whoosh per morph, a patter of ticks per drop
L_ = lambda b, cid: span[b][0] + S.local(cid, span[b][0])
W_ = lambda b, cid, w: span[b][0] + S.word_t(cid, span[b][0], w)
def patter(t0, n=40, d=3.0):
    for i in range(n): put(fx, t0 + 0.36 + d * 0.88 * (i / n) ** 1.8, tick(1700 + 25 * (i % 30)), 0.025, pan=-0.6 + 1.2 * ((i * 7) % 13) / 12)
patter(W_('bowl', 'r1', 'drop a marble')); patter(W_('bowl', 'r2', 'whichever') - 0.4)
for t in (L_('bowl', 'r2') + 0.3, span['waves'][0] + 0.8, W_('waves', 'w2', 'couple'), W_('sharp', 's1', 'high-finesse'),
          W_('walls', 'c1', 'caps'), W_('switch', 'd1', 'mirror'), L_('over', 'o2')): put(fx, t, whoosh(2.0), 0.07)
patter(L_('sharp', 's2') + 0.6); patter(L_('walls', 'c2') + 0.3); patter(W_('switch', 'd2', 'never flip') - 0.5)
patter(span['over'][0] + 0.6, d=2.6); patter(L_('over', 'o2') + 3.2, d=2.4)
put(fx, W_('sym', 'y1', 'mirror twin'), pluck(81, 0.15) + pluck(88, 0.15), 0.06)
for k, w in enumerate([('m2', 'photonic'), ('m3', 'quantum'), ('m3', 'coarser'), ('m3', 'esqueranto'), ('m4', 'synthetic'), ('m4', 'interferometers')]):
    put(fx, W_('dial', *w), pluck(76 - 2 * k, 0.12), 0.06)
put(fx, L_('twist', 'x2'), whoosh(1.4), 0.06); put(fx, L_('twist', 'x3') + 1.6, pluck(81, 0.25) + pluck(86, 0.25), 0.07)

# ---------------------------------------------------------------- mix
ir = np.arange(int(1.4 * SR)) / SR
irs = np.stack([rng.standard_normal(len(ir)) * np.exp(-ir * 4.5) for _ in range(2)], 1); irs /= np.sqrt((irs ** 2).sum(0))
def room(x, g): return x + g * np.stack([fftconvolve(x[:, k], irs[:, k])[:N] for k in range(2)], 1)
bed, fx = room(bed, 0.3), room(fx, 0.2)
v = np.zeros(N); meta = S.vo_meta()
for cid, (t0, dur, _) in S.CUE_T.items():
    if cid not in meta: continue
    x, sr = sf.read(meta[cid].get('fast', meta[cid]['file'])); x = x if x.ndim == 1 else x.mean(1)
    x = resample_poly(x, SR, sr) if sr != SR else x; i0 = int(t0 * SR); v[i0:i0 + len(x)] += x[:N - i0]
meter = pyln.Meter(SR)
if np.abs(v).max() > 0: v *= 10 ** ((-17 - meter.integrated_loudness(np.stack([v, v], 1))) / 20)
act = np.convolve((np.abs(v) > 1e-3).astype(float), np.ones(int(0.4 * SR)) / (0.4 * SR), 'same')
duck = 10 ** (-10 * np.clip(act * 3, 0, 1) / 20)
tt = np.arange(N) / SR; fade = np.clip(tt / 0.4, 0, 1) * np.clip((TOTAL - tt) / 2.0, 0, 1)
mix = (bed * 0.45 * duck[:, None] + fx * 0.55 * (0.6 + 0.4 * duck)[:, None] + v[:, None]) * fade[:, None]   # music ~5 dB, effects ~3 dB lower than the first cut
mix = mix[:int(TOTAL * SR)]
mix *= 10 ** ((-16.0 - meter.integrated_loudness(mix)) / 20); mix *= min(1.0, 0.89 / np.abs(mix).max())
sf.write(sys.argv[1], mix.astype(np.float32), SR, subtype='PCM_24')
print(sys.argv[1], round(TOTAL, 1), 's', 'LUFS', round(meter.integrated_loudness(mix), 1), 'voice', sum(c in meta for c in S.CUE_T), '/', len(S.CUE_T))
