"""Word timestamps for every VO clip (faster-whisper base.en) -> audio/vo/words.json"""
import json, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
m = WhisperModel('base.en', device='cpu', compute_type='int8', cpu_threads=4)
meta = json.load(open('audio/vo/meta.json')); out = {}
for cid, v in meta.items():
    a, sr = sf.read(v['file'], dtype='float32'); a = resample_poly(a, 16000, sr).astype(np.float32)
    segs, _ = m.transcribe(a, beam_size=5, word_timestamps=True)
    ws = [(w.word.strip(), round(w.start, 3), round(w.end, 3)) for s in segs for w in s.words]
    out[cid] = ws
    # in-phrase rate: words / time excluding gaps > 0.25 s
    if len(ws) > 1:
        speak = sum(min(ws[i+1][1], ws[i][2]) - ws[i][1] for i in range(len(ws)-1)) + (ws[-1][2]-ws[-1][1])
        gaps = [ws[i+1][1]-ws[i][2] for i in range(len(ws)-1)]
        inphrase = sum((ws[i+1][1]-ws[i][1]) for i in range(len(ws)-1) if gaps[i] < 0.25)
        n_in = sum(1 for g in gaps if g < 0.25)
        print(cid, len(ws), 'inphrase_wpm', round(n_in / inphrase * 60) if inphrase else None, flush=True)
json.dump(out, open('audio/vo/words.json', 'w'), indent=0)
