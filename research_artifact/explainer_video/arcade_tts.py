#!/usr/bin/env python3
"""Narration for the ball-game trailer and the approach explainer with Maya1 (same voice and decoder as tts_maya.py).
Writes audio/vo_arcade/<cue>.wav, a sped-up (default 1.2x) pitch-kept copy <cue>.fast.wav and meta.json (arcade_script reads the timing).
Existing cues are kept; only missing (or --force / --only) cues are generated, then all are re-timed.
usage: arcade_tts.py [--script ap_script --out audio/vo_approach] [--only v1,v2] [--force] [--seed N]"""
import os, sys, json, time, argparse, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'studio'))
import soundfile as sf
import importlib
import tts_maya as T

CUES = []

TEMPO = 1.2                                    # Fireship pace (ffmpeg atempo keeps the pitch)

def generate(a, todo, meta, mp):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from snac import SNAC
    dev = 'mps' if torch.backends.mps.is_available() else 'cpu'
    torch.set_num_threads(2)
    model = AutoModelForCausalLM.from_pretrained(os.path.join(T.M, 'maya1'), dtype=torch.bfloat16).to(dev).eval()
    tok = AutoTokenizer.from_pretrained(os.path.join(T.M, 'maya1'))
    snac = SNAC.from_pretrained(os.path.join(T.M, 'snac_24khz')).eval().to(dev)
    for beat, cid, tag, line in todo:
        k = [c[1] for c in CUES].index(cid)
        fn = os.path.join(a.out, f'{cid}.wav')
        text = (tag + ' ' + T.speakable(line)).strip()
        torch.manual_seed(a.seed + k)
        ids = tok(T.prompt(tok, text), return_tensors='pt', add_special_tokens=False).to(dev)
        t1 = time.time()
        with torch.inference_mode():
            out = model.generate(**ids, max_new_tokens=2400, min_new_tokens=28, temperature=0.4, top_p=0.9,
                                 repetition_penalty=1.1, do_sample=True, eos_token_id=T.CODE_END, pad_token_id=tok.pad_token_id)
        l1, l2, l3 = T.unpack(out[0, ids['input_ids'].shape[1]:].tolist())
        codes = [torch.tensor(l, dtype=torch.long, device=dev).unsqueeze(0) for l in (l1, l2, l3)]
        with torch.inference_mode():
            wav = T.trim(snac.decode(codes).squeeze().float().cpu().numpy())
        sf.write(fn, wav, T.SR, subtype='PCM_16')
        meta[cid] = dict(file=fn, dur=round(len(wav) / T.SR, 3), text=text, seed=a.seed + k)
        json.dump(meta, open(mp, 'w'), indent=1)
        print(f'{cid:5s} {len(wav) / T.SR:5.1f}s audio  {time.time() - t1:5.1f}s gen', flush=True)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--only', default=''); ap.add_argument('--force', action='store_true')
    ap.add_argument('--seed', type=int, default=11); ap.add_argument('--out', default='audio/vo_arcade')
    ap.add_argument('--script', default='arcade_script'); ap.add_argument('--tempo', type=float, default=TEMPO)
    a = ap.parse_args()
    CUES[:] = importlib.import_module(a.script).CUES
    os.makedirs(a.out, exist_ok=True)
    mp = os.path.join(a.out, 'meta.json')
    meta = json.load(open(mp)) if os.path.exists(mp) else {}
    only = set(x for x in a.only.split(',') if x)
    stale = lambda c: c[1] not in meta or meta[c[1]].get('text') != (c[2] + ' ' + T.speakable(c[3])).strip()   # new or edited line
    todo = [c for c in CUES if (c[1] in only if only else (a.force or stale(c)))]
    if todo: generate(a, todo, meta, mp)
    for cid in meta:
        fast = os.path.join(a.out, f'{cid}.fast.wav')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', meta[cid]['file'], '-filter:a', f'atempo={a.tempo}', fast], check=True)
        meta[cid]['fast'] = fast; meta[cid]['dur_fast'] = round(sf.info(fast).duration, 3); meta[cid]['tempo'] = a.tempo
    json.dump(meta, open(mp, 'w'), indent=1)

if __name__ == '__main__':
    main()
