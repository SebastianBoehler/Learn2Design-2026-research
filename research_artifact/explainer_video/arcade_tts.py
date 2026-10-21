#!/usr/bin/env python3
"""Narration for the ball-game trailer with Maya1 (same voice and decoder as tts_maya.py).
Writes audio/vo_arcade/<cue>.wav, a 1.2x pitch-kept copy <cue>.fast.wav and meta.json (arcade_script reads the timing).
Existing cues are kept; only missing (or --force / --only) cues are generated, then all are re-timed.
usage: arcade_tts.py [--only v1,v2] [--force] [--seed N]"""
import os, sys, json, time, argparse, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'studio'))
import soundfile as sf
import tts_maya as T
from arcade_script import CUES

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
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    mp = os.path.join(a.out, 'meta.json')
    meta = json.load(open(mp)) if os.path.exists(mp) else {}
    only = set(x for x in a.only.split(',') if x)
    todo = [c for c in CUES if (c[1] in only if only else (a.force or c[1] not in meta))]
    if todo: generate(a, todo, meta, mp)
    for cid in meta:
        fast = os.path.join(a.out, f'{cid}.fast.wav')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', meta[cid]['file'], '-filter:a', f'atempo={TEMPO}', fast], check=True)
        meta[cid]['fast'] = fast; meta[cid]['dur_fast'] = round(sf.info(fast).duration, 3); meta[cid]['tempo'] = TEMPO
    json.dump(meta, open(mp, 'w'), indent=1)

if __name__ == '__main__':
    main()
