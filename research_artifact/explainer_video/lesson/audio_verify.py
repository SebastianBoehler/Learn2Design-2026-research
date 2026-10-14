"""Decode the muxed MP4's audio, locate every VO clip by cross-correlation, measure loudness."""
import sys, json, subprocess, numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import resample_poly, fftconvolve
mp4 = sys.argv[1]
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', mp4, '-ar', '48000', '/tmp/l2d-lesson-dec.wav'], check=True)
yst, sr = sf.read('/tmp/l2d-lesson-dec.wav')
L = pyln.Meter(sr).integrated_loudness(yst)
y = resample_poly(yst.mean(1), 1, 3); sr16 = 16000
R = json.load(open('audio/mix-report.json')); meta = json.load(open('audio/vo/meta.json'))
rows = []
for c in R['cues']:
    x, xsr = sf.read(meta[c['cue']]['file']); x = resample_poly(x, sr16, xsr)[: int(1.5 * sr16)]
    a = max(0, int((c['t_start'] - 0.6) * sr16)); b = int((c['t_start'] + 0.6) * sr16) + len(x)
    cc = fftconvolve(y[a:b], x[::-1], mode='valid'); found = (a + int(np.argmax(cc))) / sr16
    rows.append((c['cue'], c['t_start'], found, (found - c['t_start']) * 1000))
out = [f'decoded integrated loudness: {L:.2f} LUFS (target -15)', f"{'cue':5s} {'planned':>8} {'found':>8} {'err ms':>7} {'frame':>6}"]
out += [f'{r[0]:5s} {r[1]:8.3f} {r[2]:8.3f} {r[3]:7.1f} {int(round(r[2]*30)):6d}' for r in rows]
out.append(f'max |err| ms = {max(abs(r[3]) for r in rows):.1f}  (AAC priming offset included)')
open('out/audio-verify.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out[:2] + out[-1:]))
