"""Decode the muxed MP4's audio and locate every VO clip by cross-correlation (±0.6 s window)."""
import sys, json, subprocess, numpy as np, soundfile as sf
from scipy.signal import resample_poly, fftconvolve
mp4 = sys.argv[1]
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', mp4, '-ac', '1', '-ar', '16000', '/tmp/dec.wav'], check=True)
y, sr = sf.read('/tmp/dec.wav')
R = json.load(open('audio/mix-report.json'))
rows = []
for c in R['cues']:
    x, xsr = sf.read(f"audio/vo/{c['i']:02d}-{c['beat']}.wav")
    x = resample_poly(x, sr, xsr)[: int(1.5 * sr)]
    a = max(0, int((c['t_start'] - 0.6) * sr)); b = int((c['t_start'] + 0.6) * sr) + len(x)
    seg = y[a:b]
    cc = fftconvolve(seg, x[::-1], mode='valid')
    k = int(np.argmax(cc)); found = (a + k) / sr
    rows.append((c['i'], c['beat'], c['beat_start'], c['t_start'], round(found, 3), round((found - c['t_start']) * 1000), int(round(found * 30))))
print(f"{'#':>2} {'beat':10s} {'cut':>6} {'planned':>8} {'found':>8} {'err ms':>7} {'frame':>6}")
for r in rows: print(f"{r[0]:02d} {r[1]:10s} {r[2]:6.2f} {r[3]:8.2f} {r[4]:8.3f} {r[5]:7d} {r[6]:6d}")
print('max |err| ms =', max(abs(r[5]) for r in rows))
