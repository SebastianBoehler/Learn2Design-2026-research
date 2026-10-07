"""Seek-safe original score + voice placement + ducking + loudness. Pure function of the
timeline: every sound is computed from absolute time t (no running oscillator state)."""
import sys, json
sys.path.insert(0, 'studio')
import numpy as np, soundfile as sf
import pyloudnorm as pyln
from scipy.signal import resample_poly, butter, sosfiltfilt, sosfilt
from timeline import BEATS, STARTS, TOTAL, start_of, unwarp, eff_dur, SEED
from narration import CUES, TICKS

SR = 48000
N = int(round(TOTAL * SR))
t = np.arange(N) / SR
rng = np.random.default_rng(SEED)
BPM = 60.0                      # every cut sits on a whole second -> on the beat
def midi(m): return 440.0 * 2 ** ((m - 69) / 12)

# ------------------------------------------------------------------ pads
CHORDS = {  # MIDI notes per beat (D dorian/aeolian colour); last beat resolves to D
    'ripple':    [50, 57, 62, 64, 65],        # Dm(add9)
    'detector':  [46, 53, 58, 62, 69],        # Bbmaj7
    'noise':     [41, 48, 57, 60, 64],        # Fmaj7
    'score':     [48, 55, 62, 64, 67],        # C(add9)
    'knobs':     [43, 50, 58, 62, 65, 69],    # Gm9
    'two':       [45, 52, 57, 62, 64],        # Asus4 (tension before the evidence)
    'squeeze':   [50, 53, 57, 62],            # Dm, darker
    'landscape': [34, 41, 50, 57, 60, 62],    # Bbmaj9, wide (payoff)
    'bet':       [41, 48, 57, 60, 64, 67],    # Fmaj9 -> resolves on D at the very end
}
def pad_voice(f, tt, pan):
    out_l = np.zeros_like(tt); out_r = np.zeros_like(tt)
    for k, det in enumerate((-0.0023, 0.0, 0.0027)):       # +-4 cents
        ff = f * (1 + det)
        sig = np.zeros_like(tt)
        for h in range(1, 7):
            if ff * h > 6000: break
            lfo = 1 + 0.25 * np.sin(2 * np.pi * (0.07 + 0.013 * h + 0.01 * k) * tt + h)
            sig += np.sin(2 * np.pi * ff * h * tt + 0.7 * h * k) * lfo / h ** 1.7
        p = pan + (k - 1) * 0.25
        out_l += sig * np.sqrt(0.5 * (1 - p)); out_r += sig * np.sqrt(0.5 * (1 + p))
    return out_l, out_r

pad = np.zeros((N, 2))
XF = 1.4
for i, b in enumerate(BEATS):
    s, e = STARTS[i], STARTS[i] + eff_dur(i)
    a0, a1 = max(0, s - XF / 2), min(TOTAL, e + XF / 2)
    i0, i1 = int(a0 * SR), int(a1 * SR)
    tt = t[i0:i1]
    env = np.ones_like(tt)
    up = np.clip((tt - (s - XF / 2)) / XF, 0, 1); dn = np.clip(((e + XF / 2) - tt) / XF, 0, 1)
    if i == 0: up = np.clip(tt / 2.5, 0, 1)
    if i == len(BEATS) - 1: dn = np.clip((TOTAL - tt) / 3.0, 0, 1)
    env = np.sin(0.5 * np.pi * up) * np.sin(0.5 * np.pi * dn)
    notes = CHORDS[b[0]]
    for j, m in enumerate(notes):
        pan = -0.5 + j / max(1, len(notes) - 1)
        l, r = pad_voice(midi(m), tt, pan * 0.6)
        w = 1.0 if m >= 45 else 0.7
        pad[i0:i1, 0] += l * env * w; pad[i0:i1, 1] += r * env * w
# final resolution: D (add9) swell in the last 2.5 s
s_res = TOTAL - 2.6
ii = int(s_res * SR); tt = t[ii:]
env = np.sin(0.5 * np.pi * np.clip((tt - s_res) / 0.9, 0, 1)) * np.clip((TOTAL - tt) / 1.6, 0, 1) ** 1.5
for j, m in enumerate([38, 50, 57, 62, 64]):
    l, r = pad_voice(midi(m), tt, (-0.5 + j / 4) * 0.6)
    pad[ii:, 0] += l * env * 0.8; pad[ii:, 1] += r * env * 0.8
sos = butter(2, 2400, 'low', fs=SR, output='sos')
pad = sosfiltfilt(sos, pad, axis=0)

# ------------------------------------------------------------------ pulse (60 BPM heartbeat)
pulse = np.zeros(N)
on = lambda bid: start_of(bid)
p_from, p_to = on('detector'), on('landscape') - 0.0
for k in range(int(np.ceil(TOTAL * BPM / 60))):
    tb = k * 60 / BPM
    in_main = p_from <= tb < p_to
    in_bet = start_of('bet') + 1.0 <= tb < TOTAL - 3.0
    if not (in_main or in_bet): continue
    g = 1.0 if in_main else 0.6
    i0 = int(tb * SR); L = int(0.45 * SR); tt = np.arange(min(L, N - i0)) / SR
    f = 46 + 26 * np.exp(-tt * 30)
    ph = 2 * np.pi * np.cumsum(f) / SR
    pulse[i0:i0 + len(tt)] += g * np.sin(ph) * np.exp(-tt * 9) * (1 - np.exp(-tt * 400))
pulse = np.stack([pulse, pulse], 1)

# ------------------------------------------------------------------ risers + landing
def riser(t_end, dur, gain):
    out = np.zeros((N, 2))
    i0, i1 = int((t_end - dur) * SR), int(t_end * SR)
    tt = (np.arange(i1 - i0) / SR) / dur                # 0..1
    noise = rng.standard_normal((i1 - i0, 2))
    # time-varying one-pole low-pass: cutoff 300 Hz -> 5 kHz
    fc = 300 * (5000 / 300) ** tt
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.zeros_like(noise); acc = np.zeros(2)
    for n in range(len(noise)):
        acc = a[n] * acc + (1 - a[n]) * noise[n]; y[n] = acc
    sweep_f = 220 * 2 ** (tt * 1.0)
    sweep = np.sin(2 * np.pi * np.cumsum(sweep_f) / SR) * 0.35
    env = tt ** 2.2 * (1 - np.clip((tt - 0.985) / 0.015, 0, 1))
    out[i0:i1] = (y * 1.8 + sweep[:, None]) * env[:, None] * gain
    return out
risers = riser(start_of('two'), 2.5, 0.55) + riser(start_of('landscape'), 3.5, 0.8)
land = np.zeros((N, 2))
i0 = int(start_of('landscape') * SR); tt = np.arange(int(2.5 * SR)) / SR
boom = np.sin(2 * np.pi * np.cumsum(38 + 20 * np.exp(-tt * 6)) / SR) * np.exp(-tt * 1.6) * (1 - np.exp(-tt * 200))
land[i0:i0 + len(tt)] += boom[:, None] * 0.9

# ------------------------------------------------------------------ number ticks
ticks = np.zeros((N, 2)); tick_log = []
TONES = {'plateau +0.447': [1320], 'basin -0.569': [990], 'gap 1.02': [660, 990]}
for bid, lt_code, name in TICKS:
    tr = start_of(bid) + unwarp(bid, lt_code)
    i0 = int(round(tr * SR)); L = int(0.35 * SR); tt = np.arange(L) / SR
    sig = sum(np.sin(2 * np.pi * f * tt) for f in TONES[name]) / len(TONES[name])
    sig += 0.25 * np.sin(2 * np.pi * 2 * TONES[name][0] * tt) * np.exp(-tt * 40)
    sig *= np.exp(-tt * (14 if 'gap' not in name else 7)) * (1 - np.exp(-tt * 900))
    ticks[i0:i0 + L] += sig[:, None] * np.array([0.9, 1.0])
    tick_log.append(dict(name=name, t=round(tr, 3), frame=int(round(tr * 30))))

# ------------------------------------------------------------------ voice
voice = np.zeros(N); cue_log = []
hp = butter(2, 85, 'high', fs=SR, output='sos')
for i, (bid, off, txt) in enumerate(CUES):
    x, sr = sf.read(f'audio/vo/{i:02d}-{bid}.wav')
    x = resample_poly(x, SR, sr)
    x = sosfilt(hp, x)
    fi, fo = int(0.006 * SR), int(0.030 * SR)          # de-click fades
    x[:fi] *= np.linspace(0, 1, fi); x[-fo:] *= np.linspace(1, 0, fo)
    t0 = start_of(bid) + off
    i0 = int(round(t0 * SR))
    end = min(N, i0 + len(x))
    voice[i0:end] += x[:end - i0]
    cue_log.append(dict(i=i, beat=bid, beat_start=round(start_of(bid), 3), t_start=round(t0, 3),
                        t_end=round(t0 + len(x) / SR, 3), beat_end=round(start_of(bid) + eff_dur([b[0] for b in BEATS].index(bid)), 3), text=txt))

meter = pyln.Meter(SR)
def lufs(x):
    return meter.integrated_loudness(x if x.ndim == 2 else np.stack([x, x], 1))
def to_lufs(x, target):
    return x * 10 ** ((target - lufs(x)) / 20)

voice = to_lufs(voice, -16.0)
music = pad * 1.0 + pulse * 0.55 + risers * 0.6 + land * 0.7
music = to_lufs(music, -19.0)
music_pre = music.copy()
ticks_n = ticks / np.abs(ticks).max() * 10 ** (-20 / 20)     # ticks peak at -20 dBFS

# ------------------------------------------------------------------ ducking (look-ahead envelope)
blk = SR // 1000
v = np.abs(voice[: N // blk * blk]).reshape(-1, blk).max(1)
v = np.concatenate([v[80:], np.zeros(80)])                     # 80 ms look-ahead
env = np.zeros_like(v); acc = 0.0
for n, x in enumerate(v):
    c = 1 - np.exp(-1 / (25 if x > acc else 420))             # 25 ms attack, 420 ms release
    acc += c * (x - acc); env[n] = acc
act = np.clip(env / (0.25 * v.max()), 0, 1)
duck_db = -6.0 * act
g = np.repeat(10 ** (duck_db / 20), blk)
g = np.concatenate([g, np.full(N - len(g), g[-1])])
music_d = music * g[:, None]

vo2 = np.stack([voice, voice], 1)
mix = vo2 + music_d + ticks_n

def limiter(x, ceil_db=-1.5, look_ms=5, rel_ms=80):
    """Deterministic look-ahead peak limiter (block = 1 ms)."""
    ceil = 10 ** (ceil_db / 20)
    blk = SR // 1000
    n = len(x) // blk * blk
    pk = np.abs(x[:n]).max(1).reshape(-1, blk).max(1)
    # look-ahead: max over the next look_ms blocks
    pad_ = np.concatenate([pk, np.zeros(look_ms)])
    win = np.max(np.stack([pad_[i:i + len(pk)] for i in range(look_ms + 1)]), 0)
    need = np.minimum(1.0, ceil / np.maximum(win, 1e-9))
    gg = np.empty_like(need); acc = 1.0; r = 1 - np.exp(-1 / rel_ms)
    for i, v in enumerate(need):
        acc = v if v < acc else acc + r * (v - acc); gg[i] = acc
    gs = np.repeat(gg, blk); gs = np.concatenate([gs, np.full(len(x) - n, gs[-1])])
    return x * gs[:, None]

for _ in range(3):                      # converge loudness after limiting
    mix = to_lufs(mix, -15.0)
    mix = limiter(mix)
sf.write('audio/mix.wav', mix.astype(np.float32), SR, subtype='PCM_24')
sf.write('audio/stem-voice.wav', vo2.astype(np.float32), SR, subtype='PCM_24')
sf.write('audio/stem-music-ducked.wav', music_d.astype(np.float32), SR, subtype='PCM_24')
sf.write('audio/stem-music-preduck.wav', music_pre.astype(np.float32), SR, subtype='PCM_24')
rep = dict(total_s=TOTAL, sr=SR, bpm=BPM,
           lufs_mix=round(lufs(mix), 2), lufs_voice=round(lufs(vo2), 2),
           lufs_music_preduck=round(lufs(music_pre), 2), lufs_music_ducked=round(lufs(music_d), 2),
           true_peak_dbtp=round(20 * np.log10(np.abs(resample_poly(mix, 4, 1, axis=0)).max()), 2),
           cuts=[dict(beat=b[0], t=round(STARTS[i], 3)) for i, b in enumerate(BEATS)],
           ticks=tick_log, cues=cue_log)
json.dump(rep, open('audio/mix-report.json', 'w'), indent=1)
print({k: v for k, v in rep.items() if k not in ('cues', 'cuts')})
for c in cue_log: print(f"{c['i']:02d} {c['beat']:10s} beat@{c['beat_start']:6.2f}  vo {c['t_start']:6.2f}-{c['t_end']:6.2f}  (beat ends {c['beat_end']:6.2f})")
