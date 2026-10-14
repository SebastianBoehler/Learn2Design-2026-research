"""Original, seek-safe score for the lesson film + VO placement + ducking + loudness.
Every sound is a pure function of absolute time; nothing is sampled or downloaded."""
import sys, json
sys.path.insert(0, 'studio')
import numpy as np, soundfile as sf
import pyloudnorm as pyln
from scipy.signal import resample_poly, butter, sosfiltfilt, sosfilt, fftconvolve
from timeline import CUE, CH_START, CH_END, TOTAL, S, E, RECAP_W, TITLE_W
from narration import CUES
import data as D

SR = 48000
N = int(round(TOTAL * SR)); t = np.arange(N) / SR
rng = np.random.default_rng(2026)
def midi(m): return 440.0 * 2 ** ((m - 69) / 12)
def seg(a, b): i0, i1 = max(0, int(a * SR)), min(N, int(b * SR)); return i0, i1

# ---------------------------------------------------------------- harmony per chapter
CH = {1: [38, 50, 57, 62, 64, 65],      # Dm9  (wonder)
      2: [34, 46, 53, 57, 62, 65],      # Bbmaj7
      3: [41, 48, 55, 57, 60, 64],      # Fmaj9
      4: [43, 50, 55, 58, 62, 65],      # Gm9
      5: [39, 46, 55, 58, 62, 67],      # Ebmaj7 (landscape opens)
      6: [36, 48, 55, 58, 62, 63],      # Cm9 (walls)
      7: [45, 52, 57, 60, 64, 67],      # Am7
      8: [39, 46, 55, 58, 62, 69],      # Ebmaj7#11
      9: [43, 50, 55, 58, 62, 69],      # Gm(add9)
      10: [41, 53, 57, 60, 64, 67],     # Fmaj9 (the library: a turn)
      11: [43, 50, 55, 58, 62, 65],     # Gm9 (the race)
      12: [36, 48, 55, 59, 62, 64],     # Cmaj9 (designs that travel)
      13: [34, 46, 53, 55, 60, 62]}     # Bb6/9 -> resolves to D
_CHORDS = [CH[k] for k in sorted(CH)]
CH = {ch: _CHORDS[(ch + 9) % len(_CHORDS)] for ch in range(0, 19)}   # v2: 19 chapters cycle the palette; 18 ends on Bb6/9
CH[18] = _CHORDS[-1]; CH[0] = _CHORDS[0]
CH5B = [36, 48, 55, 58, 62, 63]         # Cm9 alternate inside chapter 5

def pad_voice(f, tt, pan, bright=6):
    L = np.zeros_like(tt); R = np.zeros_like(tt)
    for k, det in enumerate((-0.0025, 0.0, 0.0029)):
        ff = f * (1 + det); sig = np.zeros_like(tt)
        for h in range(1, bright + 1):
            if ff * h > 7000: break
            lfo = 1 + 0.3 * np.sin(2 * np.pi * (0.05 + 0.011 * h + 0.007 * k) * tt + h * 1.3)
            sig += np.sin(2 * np.pi * ff * h * tt + 0.9 * h * k) * lfo / h ** 1.8
        p = np.clip(pan + (k - 1) * 0.3, -1, 1)
        L += sig * np.sqrt(0.5 * (1 - p)); R += sig * np.sqrt(0.5 * (1 + p))
    return L, R

def env_win(tt, a, b, fin, fout):
    up = np.clip((tt - a) / fin, 0, 1); dn = np.clip((b - tt) / fout, 0, 1)
    return np.sin(0.5 * np.pi * up) * np.sin(0.5 * np.pi * dn)

pad = np.zeros((N, 2)); air = np.zeros((N, 2))
spans = []
for ch in sorted(CH_START):
    a, b = CH_START[ch], CH_END[ch]
    spans.append((a, b, CH[ch]))
XF = 1.6
for si, (a, b, notes) in enumerate(spans):
    i0, i1 = seg(a - XF / 2, b + XF / 2); tt = t[i0:i1]
    fin = 3.0 if si == 0 else XF; fout = 3.5 if si == len(spans) - 1 else XF
    env = env_win(tt, max(0, a - XF / 2), min(TOTAL, b + XF / 2), fin, fout)
    for j, m in enumerate(notes):
        pan = (-0.6 + 1.2 * j / max(1, len(notes) - 1))
        l, r = pad_voice(midi(m), tt, pan)
        w = 0.75 if m < 45 else 1.0
        pad[i0:i1, 0] += l * env * w; pad[i0:i1, 1] += r * env * w
        if m >= 55:   # airy octave layer, slow swell
            l2, r2 = pad_voice(midi(m + 12), tt, -pan, bright=3)
            sw = 0.5 + 0.5 * np.sin(2 * np.pi * 0.031 * tt + j)
            air[i0:i1, 0] += l2 * env * sw * 0.35; air[i0:i1, 1] += r2 * env * sw * 0.35
# final resolution D(add9)
s_res = TOTAL - 4.2; i0, i1 = seg(s_res, TOTAL); tt = t[i0:i1]
env = np.sin(0.5 * np.pi * np.clip((tt - s_res) / 1.2, 0, 1)) * np.clip((TOTAL - tt) / 2.4, 0, 1) ** 1.4
for j, m in enumerate([38, 50, 57, 62, 64, 69]):
    l, r = pad_voice(midi(m), tt, -0.6 + 1.2 * j / 5)
    pad[i0:i1, 0] += l * env * 0.9; pad[i0:i1, 1] += r * env * 0.9
pad = sosfiltfilt(butter(2, 2200, 'low', fs=SR, output='sos'), pad, axis=0)
air = sosfiltfilt(butter(2, [900, 6000], 'band', fs=SR, output='sos'), air, axis=0)

# ---------------------------------------------------------------- drone under landscape chapters (3, 5, 7)
drone = np.zeros((N, 2))
for ch, root in ((11, 27), (12, 33), (13, 27), (14, 31)):   # v2: under the landscape chapters
    a, b = CH_START[ch], CH_END[ch]
    i0, i1 = seg(a, b); tt = t[i0:i1]
    env = env_win(tt, a, b, 4.0, 3.0)
    f = midi(root)
    sig = np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 1.5 * tt + 0.3) + 0.35 * np.sin(2 * np.pi * (f * 2 + 0.17) * tt)
    sig *= 0.75 + 0.25 * np.sin(2 * np.pi * 0.09 * tt)
    drone[i0:i1, 0] += sig * env; drone[i0:i1, 1] += np.roll(sig, 240) * env

# ---------------------------------------------------------------- gentle arpeggio (chapters 1, 2, 6, 7; sparse in 3-5)
arp = np.zeros((N, 2))
def pluck(f, L=1.6):
    tt = np.arange(int(L * SR)) / SR
    s = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt * 6) + 0.12 * np.sin(2 * np.pi * 3 * f * tt) * np.exp(-tt * 10))
    return s * np.exp(-tt * 2.6) * (1 - np.exp(-tt * 600))
for (a, b, notes) in spans:
    ch = [c for c in CH_START if CH_START[c] <= a + 1e-6][-1]
    step = 1.0
    up = sorted([m + 12 for m in notes if m >= 50])[:5] or [62, 65, 69]
    pattern = up + up[-2:0:-1]
    k0 = int(np.ceil(a / step)); k1 = int(b / step)
    for k in range(k0, k1):
        tb = k * step
        if tb < 2.0 or tb > TOTAL - 4.5: continue
        m = pattern[k % len(pattern)]
        x = pluck(midi(m)) * (0.8 if k % 4 == 0 else 0.55)
        i0 = int(tb * SR); i1 = min(N, i0 + len(x))
        pan = 0.35 * np.sin(k * 0.9)
        arp[i0:i1, 0] += x[:i1 - i0] * np.sqrt(0.5 * (1 - pan)); arp[i0:i1, 1] += x[:i1 - i0] * np.sqrt(0.5 * (1 + pan))
arp = sosfiltfilt(butter(2, 3500, 'low', fs=SR, output='sos'), arp, axis=0)

# ---------------------------------------------------------------- stingers + whooshes at chapter cards
fx = np.zeros((N, 2)); events = []
def whoosh(t_end, dur, gain, lo=250, hi=4500):
    i0, i1 = seg(t_end - dur, t_end); n = i1 - i0
    if n <= 0: return
    tt = np.arange(n) / n
    noise = rng.standard_normal((n, 2))
    # spectral sweep via two fixed bands crossfaded (seek-safe, vectorized)
    lo_b = sosfilt(butter(2, [lo, lo * 3], 'band', fs=SR, output='sos'), noise, axis=0)
    hi_b = sosfilt(butter(2, [hi / 3, hi], 'band', fs=SR, output='sos'), noise, axis=0)
    y = lo_b * (1 - tt[:, None]) + hi_b * tt[:, None]
    env = (tt ** 2.0) * (1 - np.clip((tt - 0.92) / 0.08, 0, 1))
    fx[i0:i1] += y * env[:, None] * gain
def bell(t0, notes, gain):
    i0, i1 = seg(t0, t0 + 3.5); tt = np.arange(i1 - i0) / SR
    for j, m in enumerate(notes):
        f = midi(m); mod = np.sin(2 * np.pi * f * 3.5 * tt) * 2.2 * np.exp(-tt * 3)
        s = np.sin(2 * np.pi * f * tt + mod) * np.exp(-tt * (1.4 + 0.3 * j)) * (1 - np.exp(-tt * 800))
        pan = -0.4 + 0.8 * j / max(1, len(notes) - 1)
        fx[i0:i1, 0] += s * gain * np.sqrt(0.5 * (1 - pan)); fx[i0:i1, 1] += s * gain * np.sqrt(0.5 * (1 + pan))
def boom(t0, gain):
    i0, i1 = seg(t0, t0 + 2.2); tt = np.arange(i1 - i0) / SR
    s = np.sin(2 * np.pi * np.cumsum(36 + 24 * np.exp(-tt * 7)) / SR) * np.exp(-tt * 2.0) * (1 - np.exp(-tt * 300))
    fx[i0:i1] += s[:, None] * gain
for ch in sorted(CH_START):
    if ch not in RECAP_W: continue
    tc = RECAP_W[ch][0]
    whoosh(tc + 0.05, 0.9, 0.35)
    bell(tc + 0.05, [CH[ch][-1] + 12, CH[ch][-3] + 12], 0.12)
    tt_ = TITLE_W[ch][0]
    whoosh(tt_ + 0.05, 1.0, 0.45)
    bell(tt_ + 0.05, [CH[ch][-1] + 12, CH[ch][-3] + 12, CH[ch][1] + 24], 0.2)
    boom(tt_ + 0.05, 0.4 if ch in (5, 7) else 0.3)
    events.append(dict(kind='recap', chapter=ch, t=round(tc + 0.05, 3)))
    events.append(dict(kind='title-stinger', chapter=ch, t=round(tt_ + 0.05, 3)))
bell(TITLE_W[1][0] + 0.05, [74, 69, 62], 0.2); boom(TITLE_W[1][0] + 0.05, 0.3)
bell(0.6, [74, 69], 0.14); events.append(dict(kind='open-bell', t=0.6))
# takeaway chime at each takeaway cue
from timeline import take_start
for ch in [c for c in sorted(CH_START) if take_start(c) is not None]:
    bell(take_start(ch) - 0.15, [CH[ch][-1] + 24], 0.06); events.append(dict(kind='takeaway-chime', chapter=ch, t=round(take_start(ch) - 0.15, 3)))

# ---------------------------------------------------------------- data ticks (sonified simulations / number reveals)
ticks = np.zeros((N, 2))
def tick(t0, f=2600, gain=1.0, dec=60, pan=0.0):
    i0, i1 = seg(t0, t0 + 0.12); tt = np.arange(i1 - i0) / SR
    s = (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 1.51 * tt)) * np.exp(-tt * dec) * (1 - np.exp(-tt * 3000))
    ticks[i0:i1, 0] += s * gain * np.sqrt(0.5 * (1 - pan)); ticks[i0:i1, 1] += s * gain * np.sqrt(0.5 * (1 + pan))
def cubic_inv(k): return 1 - (1 - k) ** (1 / 3)
def ticks_count(t0, dur, n, every=1, f0=2200, df=25, gain=0.3, dec=70):
    for k in range(every, n + 1, every):
        tick(t0 + dur * cubic_inv(k / n), f=f0 + df * (k % 24), gain=gain, dec=dec, pan=-0.6 + 1.2 * (k % 17) / 17)
ticks_count(S('b5') + 0.6, 2.2, 200, every=5, f0=3000, gain=0.14, dec=110)       # knob ticks
ticks_count(S('d1') + 0.2, 1.6, 50, f0=2200, gain=0.3)                            # 50 sample points
import ch3d, s3d
sl = ch3d.SL()
nrow = len(sl.D)
for i in range(nrow):                                                               # e1: one tick per simulated dot
    tick(S('e1') + 0.6 + i * 2.6 / nrow, f=2600 + 40 * i, gain=0.45, dec=55)
ticks_count(S('e4'), 2.2, sl.n, every=2, f0=2900, gain=0.16, dec=100)             # e4: all simulations
for k in range(len(D.POWER_CUT)): tick(S('f5') + 0.2 + 0.08 * k + 0.35, f=1900 + 30 * k, gain=0.3, dec=50)   # ribbons
ticks_count(S('h1') + 0.3, 2.4, 56, every=2, f0=3200, gain=0.13, dec=110)         # random search dots
ticks_count(S('k2') + 0.6, 2.6, 800, every=16, f0=2700, gain=0.14, dec=110)        # library fills
ticks_count(S('m1') + 0.4, 2.4, D.ADM['n'], every=40, f0=2400, gain=0.13, dec=110)  # logged transplants
ticks_count(S('k6') + 0.5, 3.6, len(D.Q['ladder']), f0=1800, df=120, gain=0.35, dec=40)   # ladder steps
for cid, off in (('d5', 1.2), ('i3', 0.9), ('i5', 0.3), ('i5', 2.9), ('e5', 0.7)):
    bell(S(cid) + off, [86, 81], 0.1); events.append(dict(kind='number-bell', cue=cid, t=round(S(cid) + off, 3)))
from ch3d_b import LEDGER
for cid, *_ in LEDGER:
    tick(S(cid) + 0.3, f=1500, gain=0.3, dec=35); tick(S(cid) + 0.36, f=2250, gain=0.22, dec=35)
events.append(dict(kind='ticks', note='b5 knobs, d1 50 samples, e1 row sims, e4 all sims (every 2nd), f5 ribbons, h1 dots, k2 library, m1 transplants, k6 ladder, ledger rows'))

# ---------------------------------------------------------------- reverb (synthetic IR) for music + fx
ir_t = np.arange(int(2.8 * SR)) / SR
irs = np.stack([rng.standard_normal(len(ir_t)) * np.exp(-ir_t * 2.3) for _ in range(2)], 1)
irs = sosfilt(butter(1, 5000, 'low', fs=SR, output='sos'), irs, axis=0); irs /= np.sqrt((irs ** 2).sum(0))
def verb(x, wet):
    y = np.stack([fftconvolve(x[:, k], irs[:, k])[:N] for k in range(2)], 1)
    return x + wet * y

# ---------------------------------------------------------------- voice
voice = np.zeros(N); cue_log = []
hp = butter(2, 80, 'high', fs=SR, output='sos')
import os
HAS_VO = os.path.exists('audio/vo/meta.json')   # silent cut: no voice, captions carry the narration
meta = json.load(open('audio/vo/meta.json')) if HAS_VO else {}
for cid, ch, txt, gap, claims, kind in (CUES if HAS_VO else []):
    x, sr = sf.read(meta[cid]['file']); x = sosfilt(hp, resample_poly(x, SR, sr))
    fi, fo = int(0.006 * SR), int(0.03 * SR); x[:fi] *= np.linspace(0, 1, fi); x[-fo:] *= np.linspace(1, 0, fo)
    i0 = int(round(S(cid) * SR)); i1 = min(N, i0 + len(x)); voice[i0:i1] += x[:i1 - i0]
    cue_log.append(dict(cue=cid, chapter=ch, t_start=round(S(cid), 3), t_end=round(S(cid) + len(x) / SR, 3), text=txt))

meter = pyln.Meter(SR)
def lufs(x): return meter.integrated_loudness(x if x.ndim == 2 else np.stack([x, x], 1))
def to_lufs(x, target): return x * 10 ** ((target - lufs(x)) / 20)

music = pad * 1.0 + air * 0.8 + drone * 0.40 + arp * 0.22
music = verb(music, 0.35)
fx = verb(fx, 0.5)
music = to_lufs(music, -20.0); fx = to_lufs(fx, -24.0) if np.abs(fx).max() > 0 else fx
voice = to_lufs(voice, -16.0) if HAS_VO else voice
ticks = ticks / np.abs(ticks).max() * 10 ** (-22 / 20)
music_pre = music.copy()

# look-ahead ducking: music -8 dB under voice, fx -3 dB
blk = SR // 1000
v = np.abs(voice[: N // blk * blk]).reshape(-1, blk).max(1)
v = np.concatenate([v[100:], np.zeros(100)])
env = np.zeros_like(v); acc = 0.0
for n, x in enumerate(v):
    cc = 1 - np.exp(-1 / (30 if x > acc else 500)); acc += cc * (x - acc); env[n] = acc
act = np.clip(env / (0.2 * v.max()), 0, 1) if HAS_VO else np.zeros_like(env)
def gain_curve(db):
    g = np.repeat(10 ** (db * act / 20), blk); return np.concatenate([g, np.full(N - len(g), g[-1])])
music_d = music * gain_curve(-8.0)[:, None]; fx_d = fx * gain_curve(-3.0)[:, None]
vo2 = np.stack([voice, voice], 1)
mix = vo2 + music_d + fx_d + ticks

def limiter(x, ceil_db=-1.5, look_ms=5, rel_ms=80):
    ceil = 10 ** (ceil_db / 20); blk = SR // 1000; n = len(x) // blk * blk
    pk = np.abs(x[:n]).max(1).reshape(-1, blk).max(1)
    pad_ = np.concatenate([pk, np.zeros(look_ms)])
    win = np.max(np.stack([pad_[i:i + len(pk)] for i in range(look_ms + 1)]), 0)
    need = np.minimum(1.0, ceil / np.maximum(win, 1e-9))
    gg = np.empty_like(need); acc = 1.0; r = 1 - np.exp(-1 / rel_ms)
    for i, vv in enumerate(need):
        acc = vv if vv < acc else acc + r * (vv - acc); gg[i] = acc
    gs = np.repeat(gg, blk); gs = np.concatenate([gs, np.full(len(x) - n, gs[-1])])
    return x * gs[:, None]
for _ in range(3):
    mix = to_lufs(mix, -15.0 if HAS_VO else -18.0); mix = limiter(mix)
sf.write('audio/mix.wav', mix.astype(np.float32), SR, subtype='PCM_24')
for nm, x in (('voice', vo2), ('music-ducked', music_d), ('music-preduck', music_pre), ('fx', fx_d), ('ticks', ticks)):
    sf.write(f'audio/stem-{nm}.wav', x.astype(np.float32), SR, subtype='PCM_24')
rep = dict(total_s=TOTAL, sr=SR, lufs_mix=round(lufs(mix), 2), lufs_voice=round(lufs(vo2), 2) if HAS_VO else None,
           lufs_music_preduck=round(lufs(music_pre), 2), lufs_music_ducked=round(lufs(music_d), 2),
           true_peak_dbtp=round(20 * np.log10(np.abs(resample_poly(mix, 4, 1, axis=0)).max()), 2),
           chapters={c: round(CH_START[c], 3) for c in CH_START}, events=events, cues=cue_log)
json.dump(rep, open('audio/mix-report.json', 'w'), indent=1)
print({k: v for k, v in rep.items() if k not in ('cues', 'events', 'chapters')})
