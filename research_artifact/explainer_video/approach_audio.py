#!/usr/bin/env python3
"""Approach explainer sound: a soft synthesized pad that changes chord with each beat, quiet UI sounds on picture
events, and the voice on top (pad ducked under it). Everything is synthesized here; nothing is sampled or downloaded.
usage: CUT=full|method approach_audio.py OUT.wav"""
import os, sys
sys.path.insert(0, 'studio')
import numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
import ap_script as S
import ex_curve as E, ex_scenes as X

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
    for j, m in enumerate(CHORDS[k % 4] if b != 'recap' else [50, 57, 62, 66, 69]):
        f = midi(m); s = sum(np.sin(2 * np.pi * f * h * (1 + dt) * tt) / h ** 2 for h in (1, 2, 3) for dt in (-0.0015, 0.0018))
        put(bed, t0 - 0.4, sosfilt(butter(2, 1800, 'low', fs=SR, output='sos'), s * e), 0.05, pan=-0.45 + 0.3 * j)

# ---------------------------------------------------------------- events
import ap_film as FM
def at(b, lt):
    if b not in span: return None
    if b in FM.SCENE:                                     # invert the scene clock warp (monotone): scene time -> beat time
        t0, t1 = span[b]; grid = np.linspace(0, t1 - t0, 2000); sc = [FM.warp(b, g, t1 - t0, t0) for g in grid]
        return t0 + float(np.interp(lt, sc, grid))
    return span[b][0] + lt
put(fx, at('detector', 2.4), whoosh(2.2), 0.10)
import ap_physics as PH                                    # how a detector works: the leak, the cap, the build-up, the switches
ws = lambda b, cid, w: span[b][0] + PH.word_t(cid, span[b][0], w)
put(fx, ws('interfere', 'd2', 'stretch') + 0.8, pluck(81, 0.2), 0.06)
put(fx, ws('power', 'w3', 'challenge') + 0.4, tone(np.linspace(140, 70, int(0.8 * SR)), 0.8, d=0.3), 0.10)
for j in range(16): put(fx, ws('cavity', 'v1', 'two mirrors') + 0.6 + 0.12 * j, tick(1800 + 60 * j), 0.025, pan=0.4 * (-1) ** j)
put(fx, ws('cavity', 'v2', 'off by') + 0.3, tone(np.linspace(600, 200, int(0.5 * SR)), 0.5, d=0.2), 0.06)
for w in ('switching', 'freeze'): put(fx, ws('squeeze', 'q2', w) + 0.3, tick(1400) + tick(900), 0.06)
for i in range(0, 200, 4): put(fx, at('knobs', S.local('k2', span['knobs'][0]) - 0.2 + 1.6 * (i / 200) ** 0.6), tick(2400 + 6 * i), 0.04, pan=-0.6 + i / 170)
for i in range(4): put(fx, at('score', 1.2 + 2.2 * i + 0.6), pluck(74 + 2 * i, 0.12), 0.06)
put(fx, at('landscape', S.local('l1', span['landscape'][0]) + 2.6), whoosh(1.4), 0.08)
put(fx, at('trap', 1.45), noise(2.6, 150, 700) * np.hanning(int(2.6 * SR)), 0.06)                      # the roll
for n in range(1, 121, 3): put(fx, at('trap', 4.8 + 3.0 * (n / 120) ** (1 / 1.6)), tick(2200 + 8 * n), 0.035)
put(fx, at('trap', 8.2), tone(np.linspace(220, 110, int(1.2 * SR)), 1.2, d=0.5), 0.10)                 # zoom-out reveal
put(fx, at('insight', S.local('i2', span['insight'][0]) + 0.45), pluck(81, 0.15), 0.07)
for i in range(0, 800, 16): put(fx, at('library', 0.3 + 2.4 * (i / 800) ** 0.6), tick(2800), 0.025, pan=-0.6 + i / 670)
for j in range(5): put(fx, at('library', S.local('b2', span['library'][0]) + 0.8 + 0.45 * j + 0.5), pluck(76 + [0, 2, 4, 7, 9][j], 0.14), 0.06)
for i in range(E.N_START): put(fx, at('audition', X.drop_time(i) + 0.45), tick(1800 + 9 * (i % 60)), 0.03, pan=-0.7 + 1.4 * (i % 23) / 22)
for r in range(3): put(fx, at('audition', X.round_time(r)), tone(np.linspace(midi(72 - 4 * r), midi(60 - 4 * r), int(0.35 * SR)), 0.35, d=0.15), 0.10)
c0, c1 = span['commit']; put(fx, c0 + 0.42 * (c1 - c0), pluck(86, 0.3) + pluck(90, 0.3), 0.08)
s0 = span['split'][0]; put(fx, at('split', 1.6), tone(np.linspace(900, 400, int(0.12 * SR)), 0.12, d=0.04), 0.12)
for n in range(24): put(fx, at('split', 1.6 + X.HOP * (n + 1)), tick(1600), 0.03, pan=0.3 * (-1) ** n)
xb = S.CUE_T['x2'][0] + 0.2; put(fx, xb, pluck(83, 0.08), 0.08); put(fx, xb + 0.08, pluck(88, 0.2), 0.08)
for i in range(8): put(fx, at('result', 1.6 + 0.2 * i + 0.6), pluck(69 + [0, 2, 4, 5, 7, 9, 11, 12][i], 0.12), 0.05)
if 'after' in span:
    for j in range(10): put(fx, at('after', 0.6 + 0.08 * j), pluck(62 + 2 * j, 0.06), 0.05)
    p2 = S.local('p2', span['after'][0])
    for k in range(26): put(fx, at('after', p2 + 0.6 + 0.14 * k + 0.4), pluck(74 + [0, 2, 4, 7, 9][k % 5], 0.08), 0.04, pan=-0.6 + 1.2 * (k % 7) / 6)
for j in range(6): put(fx, at('library', S.local('b3', span['library'][0]) + 2.2 + 0.55 * j + 0.9), pluck(79 + [0, 2, 4, 7, 9, 12][j], 0.1), 0.05)
put(fx, at('recap', 0.0), tone(np.linspace(90, 45, int(1.5 * SR)), 1.5, d=0.6), 0.25)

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
