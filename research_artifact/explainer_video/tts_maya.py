#!/usr/bin/env python3
"""Narration with Maya1 (maya-research/maya1, Apache-2.0) + SNAC 24 kHz, on Apple Silicon (PyTorch MPS).
One clip per cue -> audio/vo/<cue>.wav and audio/vo/meta.json ({cue: {file, dur}}), which timeline.py reads.
usage: tts_maya.py [--only cue,cue] [--force] [--seed N]"""
import os, sys, json, time, argparse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'studio'))
import numpy as np, soundfile as sf, torch
from narration import CUES

M = os.environ.get('L2D_MODELS', os.path.expanduser('~/.cache/l2d-studio/models'))
VOICE = ("Male narrator in his early 30s with an American accent, energetic tech-explainer delivery, "
         "crisp diction, quick but clear pacing, warm and slightly playful, close studio microphone.")
TAGS = {   # optional emotion tags for the joke beats (Maya1 inline tags)
    'o3': '<excited>', 'x1b': '', 'x5c': '<chuckle>', 'x10d': '<sarcastic>', 'x16a': '<chuckle>', 'x12c': '',
}
CODE_START, CODE_END, CODE_OFF = 128257, 128258, 128266
SNAC_MIN, SNAC_MAX = 128266, 156937
SOH, EOH, SOA, TEXT_EOT = 128259, 128260, 128261, 128009
SR = 24000

def speakable(txt):
    return (txt.replace('−', 'minus ').replace('×', ' times ').replace('~', 'about ').replace('—', ', '))

def prompt(tok, text):
    d = lambda i: tok.decode([i])
    return d(SOH) + tok.bos_token + f'<description="{VOICE}"> {text}' + d(TEXT_EOT) + d(EOH) + d(SOA) + d(CODE_START)

def unpack(ids):
    if CODE_END in ids: ids = ids[:ids.index(CODE_END)]
    ids = [i for i in ids if SNAC_MIN <= i <= SNAC_MAX]
    n = len(ids) // 7; l1, l2, l3 = [], [], []
    for f in range(n):
        s = [(x - CODE_OFF) % 4096 for x in ids[f * 7:(f + 1) * 7]]
        l1.append(s[0]); l2 += [s[1], s[4]]; l3 += [s[2], s[3], s[5], s[6]]
    return l1, l2, l3

def trim(x, thr=10 ** (-42 / 20), pad=0.06):
    a = np.abs(x); w = int(0.02 * SR)
    e = np.convolve(a, np.ones(w) / w, 'same')
    idx = np.where(e > thr)[0]
    if not len(idx): return x
    i0 = max(0, idx[0] - int(pad * SR)); i1 = min(len(x), idx[-1] + int(pad * SR))
    y = x[i0:i1].copy(); f = int(0.01 * SR)
    y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f)
    return y

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--only', default=''); ap.add_argument('--force', action='store_true')
    ap.add_argument('--seed', type=int, default=7); ap.add_argument('--out', default='audio/vo')
    a = ap.parse_args()
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from snac import SNAC
    dev = 'mps' if torch.backends.mps.is_available() else 'cpu'
    t0 = time.time()
    model = AutoModelForCausalLM.from_pretrained(os.path.join(M, 'maya1'), dtype=torch.bfloat16).to(dev).eval()
    tok = AutoTokenizer.from_pretrained(os.path.join(M, 'maya1'))
    snac = SNAC.from_pretrained(os.path.join(M, 'snac_24khz')).eval().to(dev)
    print(f'loaded on {dev} in {time.time() - t0:.1f}s', flush=True)
    os.makedirs(a.out, exist_ok=True)
    mp = os.path.join(a.out, 'meta.json')
    meta = json.load(open(mp)) if os.path.exists(mp) else {}
    only = set(x for x in a.only.split(',') if x)
    for k, (cid, ch, txt, gap, claims, kind) in enumerate(CUES):
        if only and cid not in only: continue
        fn = os.path.join(a.out, f'{cid}.wav')
        if os.path.exists(fn) and cid in meta and not a.force: continue
        text = (TAGS.get(cid, '') + ' ' + speakable(txt)).strip()
        torch.manual_seed(a.seed + k)
        ids = tok(prompt(tok, text), return_tensors='pt', add_special_tokens=False).to(dev)
        t1 = time.time()
        with torch.inference_mode():
            out = model.generate(**ids, max_new_tokens=2048, min_new_tokens=28, temperature=0.4, top_p=0.9,
                                 repetition_penalty=1.1, do_sample=True, eos_token_id=CODE_END, pad_token_id=tok.pad_token_id)
        gen = out[0, ids['input_ids'].shape[1]:].tolist()
        l1, l2, l3 = unpack(gen)
        codes = [torch.tensor(l, dtype=torch.long, device=dev).unsqueeze(0) for l in (l1, l2, l3)]
        with torch.inference_mode():
            wav = snac.decode(codes).squeeze().float().cpu().numpy()
        wav = trim(wav)
        sf.write(fn, wav, SR, subtype='PCM_16')
        dt = time.time() - t1
        meta[cid] = dict(file=fn, dur=round(len(wav) / SR, 3), text=text, seed=a.seed + k)
        json.dump(meta, open(mp, 'w'), indent=1)
        print(f'{cid:6s} {len(wav) / SR:5.1f}s audio  {dt:5.1f}s gen  ({len(gen) / dt:4.0f} tok/s)', flush=True)

if __name__ == '__main__':
    main()
