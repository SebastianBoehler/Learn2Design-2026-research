"""One WAV per narration cue, Kokoro-82M (local). Trims silence, de-click fades."""
import sys, os, json
sys.path.insert(0, 'studio')
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from narration import CUES, VOICE, SPEED, LANG
M = '/workspace/artifacts/video-studio/models/'
k = Kokoro(M + 'kokoro-v1.0.onnx', M + 'voices-v1.0.bin')
os.makedirs('audio/vo', exist_ok=True)
only = set(sys.argv[1:])
meta = json.load(open('audio/vo/meta.json')) if (only and os.path.exists('audio/vo/meta.json')) else {}
for cid, ch, txt, gap, claims in CUES:
    if only and cid not in only: continue
    s, sr = k.create(txt, voice=VOICE, speed=SPEED, lang=LANG)
    s = np.asarray(s, np.float32)
    thr = 10 ** (-45 / 20) * np.abs(s).max(); nz = np.where(np.abs(s) > thr)[0]
    s = s[max(nz[0] - int(0.02 * sr), 0): nz[-1] + int(0.10 * sr)]
    f = int(0.006 * sr); s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f)
    fn = f'audio/vo/{cid}.wav'; sf.write(fn, s, sr)
    meta[cid] = dict(file=fn, sr=sr, dur=round(len(s) / sr, 3), words=len(txt.split()), text=txt)
    print(f'{cid:4s} {len(s)/sr:6.2f}s  {len(txt.split())/(len(s)/sr)*60:5.0f} wpm  {txt[:60]}', flush=True)
json.dump(meta, open('audio/vo/meta.json', 'w'), indent=1)
tot = sum(m['dur'] for m in meta.values()); w = sum(m['words'] for m in meta.values())
print('speech total', round(tot, 1), 's  words', w, ' wpm', round(w / tot * 60))
