"""Synthesize one WAV per narration cue with Kokoro-82M (local, open-source)."""
import sys, os, json
sys.path.insert(0, 'studio')
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from narration import CUES, VOICE, SPEED
M = '/workspace/artifacts/video-studio/models/'
k = Kokoro(M + 'kokoro-v1.0.onnx', M + 'voices-v1.0.bin')
os.makedirs('audio/vo', exist_ok=True)
meta = []
for i, (beat, off, txt) in enumerate(CUES):
    samples, sr = k.create(txt, voice=VOICE, speed=SPEED, lang='en-us')
    samples = np.asarray(samples, np.float32)
    # trim leading/trailing silence (< -45 dBFS)
    thr = 10 ** (-45 / 20) * np.abs(samples).max()
    nz = np.where(np.abs(samples) > thr)[0]
    samples = samples[max(nz[0] - int(0.02 * sr), 0): nz[-1] + int(0.08 * sr)]
    fn = f'audio/vo/{i:02d}-{beat}.wav'
    sf.write(fn, samples, sr)
    meta.append(dict(i=i, beat=beat, offset=off, text=txt, file=fn, sr=sr, dur=round(len(samples) / sr, 3)))
    print(f'{i:02d} {beat:10s} off={off:4.1f} dur={len(samples)/sr:5.2f}s end={off+len(samples)/sr:5.2f}  {txt[:50]}')
json.dump(meta, open('audio/vo/meta.json', 'w'), indent=1)
