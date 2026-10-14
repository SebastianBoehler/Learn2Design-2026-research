#!/usr/bin/env python3
"""Studio CLI.  still | sheet | cards | strip | video | check"""
import sys, os, argparse, subprocess, hashlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'studio'))
import numpy as np, skia
from film import frame
from timeline import TOTAL, FPS, CH_START, CH_END, CUE, ORDER, TITLE_W, RECAP_W
from core import text, PAPER, argb

def sheet(times, out, cols=4, labels=None, thumbw=480):
    imgs = [frame(t) for t in times]
    W, H = 1920, 1080; tw = thumbw; th = int(H * tw / W)
    rows = (len(imgs) + cols - 1) // cols; pad, cap = 14, 30
    surf = skia.Surface(cols * tw + (cols + 1) * pad, rows * (th + cap) + (rows + 1) * pad)
    with surf as c:
        c.clear(argb((40, 40, 38)))
        for k, (img, t) in enumerate(zip(imgs, times)):
            r, q = divmod(k, cols); x = pad + q * (tw + pad); y = pad + r * (th + cap + pad)
            c.drawImageRect(img, skia.Rect.MakeXYWH(x, y + cap, tw, th), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
            text(c, (labels[k] if labels else '') + f'  t={t:.2f}s', x, y + 21, 'mono', 15, PAPER)
    surf.makeImageSnapshot().save(out, skia.kPNG); print(out)

def beat_times(chs=None, frac=0.75):
    ts, labs = [], []
    for cid in ORDER:
        s, e, ch = CUE[cid]
        if chs and ch not in chs: continue
        ts.append(s + (e - s) * frac); labs.append(f'ch{ch} {cid}')
    return ts, labs

def _raw(t):
    return frame(t).toarray(colorType=skia.kRGBA_8888_ColorType).tobytes()

def video(out, workers=8, t0=0.0, t1=None):
    from multiprocessing import Pool
    t1 = TOTAL if t1 is None else t1
    fr = list(range(int(round(t0 * FPS)), int(round(t1 * FPS))))
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '1920x1080', '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(workers) as pool:
        for k, buf in enumerate(pool.imap(_raw, [f / FPS for f in fr], chunksize=6)):
            p.stdin.write(buf)
            if k % 300 == 0: print(f'frame {k}/{len(fr)}', flush=True)
    p.stdin.close(); p.wait(); print(out, p.returncode)

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd'); ap.add_argument('t', nargs='*', type=float)
    ap.add_argument('-o', default=None); ap.add_argument('--workers', type=int, default=8)
    a = ap.parse_args()
    os.makedirs('out', exist_ok=True)
    if a.cmd == 'still':
        for t in a.t: frame(t).save(a.o or f'out/still-{t:06.2f}.png', skia.kPNG); print(t)
    elif a.cmd == 'sheet':
        chs = [int(x) for x in a.t] if a.t else None
        ts, labs = beat_times(chs); sheet(ts, a.o or 'out/contact.png', labels=labs)
    elif a.cmd == 'chapters':
        ts, labs = [], []
        for ch in sorted(CH_START):
            for cid in [c for c in ORDER if CUE[c][2] == ch]:
                s, e, _ = CUE[cid]; ts.append(s + (e - s) * 0.8); labs.append(f'ch{ch} {cid}')
        sheet(ts, a.o or 'out/contact-chapters.png', cols=6, labels=labs, thumbw=400)
    elif a.cmd == 'cards':
        ts = [RECAP_W[c][0] + 1.6 for c in sorted(RECAP_W)] + [TITLE_W[c][0] + 1.4 for c in sorted(TITLE_W)]
        sheet(ts, a.o or 'out/cards.png', cols=5, thumbw=420)
    elif a.cmd == 'strip':
        ts = [x for t in a.t for x in (t - 0.4, t - 0.2, t, t + 0.2, t + 0.4, t + 0.6)]
        sheet(ts, a.o or 'out/strip.png', cols=6, thumbw=400)
    elif a.cmd == 'video':
        t0 = a.t[0] if a.t else 0.0; t1 = a.t[1] if len(a.t) > 1 else None
        video(a.o or 'out/learn2design-lesson-16x9-silent.mp4', a.workers, t0, t1)
    elif a.cmd == 'check':
        h = [hashlib.sha256(frame(t).toarray().tobytes()).hexdigest()[:16] for t in (a.t or [3.3, 44.1]) for _ in range(2)]
        print(h, 'DETERMINISTIC' if all(h[i] == h[i + 1] for i in range(0, len(h), 2)) else 'NONDETERMINISTIC')
