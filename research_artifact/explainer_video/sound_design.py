#!/usr/bin/env python3
"""Sound design for the film: no music bed, only short, clean UI sounds placed on picture events
(Apple-keynote restraint). Every sound is synthesized here; nothing is sampled or downloaded.
Writes audio/sfx.wav and audio/mix.wav; when audio/vo/meta.json exists (tts_maya.py) the narration is mixed on top."""
import sys, os, json
sys.path.insert(0, 'studio')
import numpy as np, soundfile as sf
import pyloudnorm as pyln
from scipy.signal import butter, sosfilt, fftconvolve
from timeline import CUE, CH_START, CH_END, TOTAL, S, E, RECAP_W, TITLE_W, KIND, ORDER, take_start
import data as D

SR = 48000
N = int(round(TOTAL * SR)) + SR
out = np.zeros((N, 2))
rng = np.random.default_rng(2026)
log = []

def put(t0, sig, gain, pan=0.0):
    i0 = int(round(t0 * SR))
    if i0 < 0 or i0 >= N: return
    sig = sig[:N - i0]
    out[i0:i0 + len(sig), 0] += sig * gain * np.sqrt(0.5 * (1 - pan))
    out[i0:i0 + len(sig), 1] += sig * gain * np.sqrt(0.5 * (1 + pan))

def env(n, a_ms, d_s):
    tt = np.arange(n) / SR
    return (1 - np.exp(-tt / (a_ms / 1000))) * np.exp(-tt / d_s)

# ---------------------------------------------------------------- the kit
def tap(f=2400, dur=0.05):                 # a soft UI tap: filtered transient with a faint pitch
    n = int(dur * SR); tt = np.arange(n) / SR
    s = rng.standard_normal(n) * env(n, 0.3, 0.006) + 0.6 * np.sin(2 * np.pi * f * tt) * env(n, 0.5, 0.012)
    return sosfilt(butter(2, [600, 9000], 'band', fs=SR, output='sos'), s)

def thump(f0=62, dur=0.5):                 # low, round hit for chapter cards
    n = int(dur * SR); tt = np.arange(n) / SR
    f = f0 * (1 + 0.8 * np.exp(-tt * 40))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 1.5, 0.16)

def air(dur=0.7, lo=900, hi=7000, rise=True):   # short filtered-noise sweep (whoosh) into a cut
    n = int(dur * SR); k = np.arange(n) / n
    x = rng.standard_normal(n)
    a = sosfilt(butter(2, [lo, lo * 2.5], 'band', fs=SR, output='sos'), x)
    b = sosfilt(butter(2, [hi / 2.5, hi], 'band', fs=SR, output='sos'), x)
    y = a * (1 - k) + b * k if rise else a * k + b * (1 - k)
    shape = np.sin(np.pi * k) ** 2
    return y * shape

def glass(notes=(88, 95), dur=1.6):        # two-partial chime: clean, bright, quick decay
    n = int(dur * SR); tt = np.arange(n) / SR; s = np.zeros(n)
    for j, m in enumerate(notes):
        f = 440 * 2 ** ((m - 69) / 12)
        s += (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-tt * 9)) * np.exp(-tt * (3.2 + j)) * (1 if j == 0 else 0.55)
    return s * (1 - np.exp(-tt * 900))

def pop(f0=1100, f1=420, dur=0.11):        # sticker pop: a quick pitch drop
    n = int(dur * SR); tt = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-tt * 45)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.4, 0.035)

def slam(dur=0.35):                        # heavy-type slam in the cold open: thump + click
    t_ = thump(70, dur); c = tap(3200, 0.04)
    t_[:len(c)] += c * 0.8
    return t_

def tick(f=2600, dur=0.03):
    n = int(dur * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * f * tt) * env(n, 0.2, 0.006)

def ticks(t0, span, n, every=1, f0=2400, df=18, gain=0.05):
    for k in range(every, n + 1, every):
        q = 1 - (1 - k / n) ** (1 / 3)
        put(t0 + span * q, tick(f0 + df * (k % 24)), gain, pan=-0.5 + (k % 11) / 11)

# ---------------------------------------------------------------- placement
def ev(kind, t, gain, sig, pan=0.0):
    put(t, sig, gain, pan); log.append(dict(kind=kind, t=round(t, 3)))

# cold open: three slams, then the title shimmer
for i in range(3): ev('slam', S('o1') + 0.15 + i * 0.55, 0.55, slam())
ev('pop', S('o2') + 0.4, 0.22, pop())
ev('air', S('o3') - 0.4, 0.10, air(0.6))
ev('glass', S('o3') + 0.2, 0.16, glass((81, 88)))

for ch in sorted(CH_START):
    if ch in RECAP_W:
        ev('recap', RECAP_W[ch][0] + 0.05, 0.08, air(0.5, rise=False))
    t0, t1 = TITLE_W[ch]
    if t1 > t0:                                     # chapter title card
        ev('air', t0 - 0.35, 0.09, air(0.45))
        ev('thump', t0 + 0.02, 0.42, thump())
        ev('tap', t0 + 0.2, 0.10, tap(1800))
    ts = take_start(ch)
    if ts is not None:
        ev('glass', ts - 0.1, 0.12, glass())

for cid in ORDER:                                    # a whisper of a tap on every new content beat
    if KIND[cid] == 'c' and CUE[cid][2] > 0:
        ev('cue', S(cid) - 0.04, 0.035, tap(2200 + 150 * (sum(map(ord, cid)) % 5)))

STICKERS = [('x1b', 3.4), ('x2d', 1.4), ('x3c', 3.4), ('x4c', 2.4), ('x5c', 3.6), ('x6c', 1.6), ('x7c', 2.0),
            ('x10d', 1.8), ('x12b', 1.2), ('g6', 4.2), ('x16a', 0.6)]
for cid, off in STICKERS: ev('pop', S(cid) + off, 0.20, pop())
ev('reveal', S('x15a') - 0.2, 0.10, air(0.9)); ev('reveal-hit', S('x15a') + 0.8, 0.4, thump(48, 0.9))
ev('glass', S('x15a') + 1.8, 0.14, glass((76, 83)))

# data, sonified quietly: each count is real (knobs, samples, simulations, library, transplants)
ticks(S('b5') + 0.6, 2.2, 200, every=5, f0=3000)
ticks(S('d1') + 0.2, 1.6, 50, f0=2200, gain=0.06)
ticks(S('e4'), 2.2, 154, every=2, f0=2900)
ticks(S('k2') + 0.6, 2.6, D.Q['library_entries'], every=16, f0=2700)
ticks(S('m1') + 0.4, 2.4, D.ADM['n'], every=40, f0=2400)
ticks(S('x10c') + 0.3, 2.2, 140, every=2, f0=2600)
ticks(S('k6') + 0.5, 3.6, len(D.Q['ladder']), f0=1800, df=140, gain=0.12)

# a short room so the sounds sit in one space, then a gentle master
ir_t = np.arange(int(0.9 * SR)) / SR
irs = np.stack([rng.standard_normal(len(ir_t)) * np.exp(-ir_t * 6.5) for _ in range(2)], 1)
irs = sosfilt(butter(1, 6000, 'low', fs=SR, output='sos'), irs, axis=0); irs /= np.sqrt((irs ** 2).sum(0))
out = out + 0.18 * np.stack([fftconvolve(out[:, k], irs[:, k])[:N] for k in range(2)], 1)
out = sosfilt(butter(1, 30, 'high', fs=SR, output='sos'), out, axis=0)
out = out[:int(round(TOTAL * SR))]
pk = np.abs(out).max(); out *= 10 ** (-3 / 20) / max(pk, 1e-9)
os.makedirs('audio', exist_ok=True)
sf.write('audio/sfx.wav', out.astype(np.float32), SR, subtype='PCM_24')

mix = out
MP = 'audio/vo/meta.json'
HAS_VO = os.path.exists(MP)
if HAS_VO:                                            # narration: each cue clip placed at its cue start
    from scipy.signal import resample_poly
    meta = json.load(open(MP)); v = np.zeros(len(out))
    for cid in ORDER:
        if cid not in meta: continue
        x, sr = sf.read(meta[cid]['file'])
        x = x if x.ndim == 1 else x.mean(1)
        x = resample_poly(x, SR, sr) if sr != SR else x
        x = sosfilt(butter(2, 70, 'high', fs=SR, output='sos'), x)
        i0 = int(round(S(cid) * SR)); i1 = min(len(v), i0 + len(x)); v[i0:i1] += x[:i1 - i0]
    meter = pyln.Meter(SR)
    v2 = np.stack([v, v], 1)
    v2 *= 10 ** ((-16 - meter.integrated_loudness(v2)) / 20)
    act = np.convolve((np.abs(v) > 1e-3).astype(float), np.ones(int(0.3 * SR)) / (0.3 * SR), 'same')
    mix = v2 + out * 0.5 * (10 ** (-6 * np.clip(act * 3, 0, 1) / 20))[:, None]   # sound design sits ~6 dB under the voice
    mix *= min(1.0, 10 ** (-1 / 20) / np.abs(mix).max())
    sf.write('audio/voice.wav', v2.astype(np.float32), SR, subtype='PCM_24')
sf.write('audio/mix.wav', mix.astype(np.float32), SR, subtype='PCM_24')
json.dump(dict(total_s=TOTAL, events=len(log), voice=HAS_VO, log=log[:400]), open('audio/sfx-report.json', 'w'), indent=1)
print('events', len(log), 'voice', HAS_VO)
