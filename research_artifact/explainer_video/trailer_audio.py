#!/usr/bin/env python3
"""Original trailer score, synthesized (nothing sampled or downloaded): pulse, pads, a hit on every cut, a swell into the end card.
usage: trailer_audio.py trailer OUT.wav"""
import sys
sys.path.insert(0, 'studio')
import numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve
import cuts

SR = 48000
kind, out = sys.argv[1], sys.argv[2]
tl, TOTAL = cuts.timeline(cuts.TRAILER)
END = TOTAL - cuts.CLOSE
N = int(TOTAL * SR); t = np.arange(N) / SR
rng = np.random.default_rng(7)
def midi(m): return 440.0 * 2 ** ((m - 69) / 12)
mix = np.zeros((N, 2))

# pads: Dm9 -> Bbmaj7 -> Fmaj9 -> Gm9 -> (end) D(add9), changing with the story beats
prog = [[38, 50, 57, 62, 64, 65], [34, 46, 53, 57, 62, 65], [41, 48, 55, 57, 60, 64], [43, 50, 55, 58, 62, 65]]
cuts_t = [t0 for t0, _ in tl]
bounds = [0.0] + [cuts_t[len(cuts_t) * k // 4] for k in (1, 2, 3)] + [END]
for k, notes in enumerate(prog):
    a, b = bounds[k], bounds[k + 1]
    env = np.clip((t - a + 0.8) / 1.6, 0, 1) * np.clip((b + 0.8 - t) / 1.6, 0, 1)
    for j, m in enumerate(notes):
        f = midi(m); pan = -0.6 + 1.2 * j / 5
        s = sum(np.sin(2 * np.pi * f * h * (1 + d) * t + h) / h ** 1.7 for h in (1, 2, 3) for d in (-0.002, 0.0025))
        mix[:, 0] += s * env * np.sqrt(0.5 * (1 - pan)) * 0.10; mix[:, 1] += s * env * np.sqrt(0.5 * (1 + pan)) * 0.10
res = np.clip((t - END) / 0.8, 0, 1) * np.clip((TOTAL - t) / 2.5, 0, 1)
for j, m in enumerate([38, 50, 57, 62, 64, 69, 74]):
    s = np.sin(2 * np.pi * midi(m) * t) + 0.3 * np.sin(2 * np.pi * midi(m) * 2 * t)
    mix += (s * res * 0.11)[:, None]
mix = sosfiltfilt(butter(2, 3000, 'low', fs=SR, output='sos'), mix, axis=0)

# pulse: 100 bpm eighths on D, builds through the piece, stops for the end card
bpm = 100; step = 60 / bpm / 2
build = np.clip(t / END, 0, 1) ** 1.3
for k in range(int(END / step)):
    t0 = k * step; i0 = int(t0 * SR); L = int(0.22 * SR); i1 = min(N, i0 + L)
    tt = np.arange(i1 - i0) / SR
    f = midi(38 if k % 8 < 6 else 41)
    s = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 14) * (0.55 if k % 2 == 0 else 0.3)
    mix[i0:i1] += (s * (0.25 + 0.75 * build[i0]))[:, None] * 0.5
    hh = rng.standard_normal(i1 - i0) * np.exp(-tt * 70) * 0.05 * build[i0]
    mix[i0:i1, k % 2] += sosfilt(butter(2, 7000, 'high', fs=SR, output='sos'), hh)

# a soft hit on every cut, a deeper one on the turn card and the end
def hit(t0, g):
    i0 = int(t0 * SR); i1 = min(N, i0 + int(1.8 * SR)); tt = np.arange(i1 - i0) / SR
    s = np.sin(2 * np.pi * np.cumsum(40 + 50 * np.exp(-tt * 9)) / SR) * np.exp(-tt * 2.4) * (1 - np.exp(-tt * 400))
    mix[i0:i1] += (s * g)[:, None]
def whoosh(t1, dur, g):
    i0 = max(0, int((t1 - dur) * SR)); i1 = min(N, int(t1 * SR)); n = i1 - i0
    k = np.arange(n) / max(n, 1)
    y = sosfilt(butter(2, [400, 6000], 'band', fs=SR, output='sos'), rng.standard_normal((n, 2)), axis=0)
    mix[i0:i1] += y * (k ** 2.2)[:, None] * g
for t0, shot in tl:
    big = shot[0] == 'CARD'
    hit(t0, 0.55 if big else 0.22); whoosh(t0, 0.5 if big else 0.25, 0.12 if big else 0.05)
whoosh(END, 2.4, 0.25); hit(END, 0.8); hit(0.15, 0.5)

ir = np.arange(int(2.2 * SR)) / SR
irs = np.stack([rng.standard_normal(len(ir)) * np.exp(-ir * 2.6) for _ in range(2)], 1); irs /= np.sqrt((irs ** 2).sum(0))
mix = mix + 0.25 * np.stack([fftconvolve(mix[:, k], irs[:, k])[:N] for k in range(2)], 1)
fade = np.clip(t / 0.05, 0, 1) * np.clip((TOTAL - t) / 0.6, 0, 1)
mix *= fade[:, None]
meter = pyln.Meter(SR)
mix *= 10 ** ((-14.0 - meter.integrated_loudness(mix)) / 20)
mix *= min(1.0, 0.89 / np.abs(mix).max())
sf.write(out, mix.astype(np.float32), SR, subtype='PCM_24')
print(out, round(TOTAL, 2), 'LUFS', round(meter.integrated_loudness(mix), 1))
