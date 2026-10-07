#!/usr/bin/env python3
"""Studio CLI.  still | sheet | strip | video | check"""
import sys, os, argparse, subprocess, hashlib
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'studio'))
import numpy as np, skia
from film import frame
from timeline import TOTAL, FPS, CH_START, CH_END
from core import text, INK, PAPER, STONE, argb

def save(img, path):
    img.save(path, skia.kPNG)

def still(t, fmt, out):
    save(frame(t, fmt), out); print(out)

def sheet(times, fmt, out, cols=None, labels=None, thumbw=None):
    imgs = [frame(t, fmt) for t in times]
    W, H = imgs[0].width(), imgs[0].height()
    cols = cols or (3 if fmt == 'wide' else 5)
    tw = thumbw or (640 if fmt == 'wide' else 360)
    th = int(H * tw / W)
    rows = (len(imgs) + cols - 1) // cols
    pad, cap = 14, 30
    SW, SH = cols * tw + (cols + 1) * pad, rows * (th + cap) + (rows + 1) * pad
    surf = skia.Surface(SW, SH)
    with surf as c:
        c.clear(argb((40, 40, 38)))
        for k, (img, t) in enumerate(zip(imgs, times)):
            r, q = divmod(k, cols)
            x = pad + q * (tw + pad); y = pad + r * (th + cap + pad)
            c.drawImageRect(img, skia.Rect.MakeXYWH(x, y + cap, tw, th), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
            lab = (labels[k] if labels else '') + f'  t={t:.2f}s  f={int(round(t*FPS))}'
            text(c, lab, x, y + 21, 'mono', 15, PAPER)
    save(surf.makeImageSnapshot(), out); print(out)

def beat_times(chs=None):
    from timeline import CUE
    ts, labs = [], []
    for cid, (s, e, ch) in CUE.items():
        if chs and ch not in chs: continue
        ts.append(s + (e - s) * 0.7); labs.append(f'ch{ch} {cid}')
    return ts, labs

def video(fmt, out, workers=8):
    from multiprocessing import Pool
    n = int(round(TOTAL * FPS))
    W, H = (1920, 1080) if fmt == 'wide' else (1080, 1920)
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(workers) as pool:
        for k, buf in enumerate(pool.imap(_raw, [(f / FPS, fmt) for f in range(n)], chunksize=4)):
            p.stdin.write(buf)
            if k % 150 == 0: print(f'{fmt} frame {k}/{n}', flush=True)
    p.stdin.close(); p.wait(); print(out, p.returncode)

def _raw(args):
    t, fmt = args
    img = frame(t, fmt)
    arr = img.toarray(colorType=skia.kRGBA_8888_ColorType)
    return arr.tobytes()

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd'); ap.add_argument('t', nargs='*', type=float)
    ap.add_argument('--fmt', default='wide'); ap.add_argument('-o', default=None)
    a = ap.parse_args()
    os.makedirs('out', exist_ok=True)
    if a.cmd == 'still':
        for t in a.t: still(t, a.fmt, a.o or f'out/still-{a.fmt}-{t:06.2f}.png')
    elif a.cmd == 'sheet':
        chs = [int(x) for x in a.t] if a.t else None
        ts, labs = beat_times(chs); sheet(ts, a.fmt, a.o or f'out/contact-{a.fmt}.png', labels=labs, cols=4, thumbw=480)
    elif a.cmd == 'cards':
        ts = [CH_START[c] + 1.3 for c in sorted(CH_START) if c > 1]
        sheet(ts, a.fmt, a.o or 'out/cards.png', labels=[f'card {c}' for c in sorted(CH_START) if c > 1], cols=3, thumbw=600)
    elif a.cmd == 'strip':
        ts = [x for t in a.t for x in (t - 0.4, t - 0.2, t, t + 0.2, t + 0.4, t + 0.6)]
        sheet(ts, a.fmt, a.o or f'out/strip-{a.fmt}.png', cols=6, thumbw=420 if a.fmt == 'wide' else 240)
    elif a.cmd == 'video':
        video(a.fmt, a.o or 'out/learn2design-longform-16x9-silent.mp4')
    elif a.cmd == 'check':
        h = [hashlib.sha256(frame(t, a.fmt).toarray().tobytes()).hexdigest()[:16] for t in (a.t or [3.3, 44.1]) for _ in range(2)]
        print(h, 'DETERMINISTIC' if all(h[i] == h[i + 1] for i in range(0, len(h), 2)) else 'NONDETERMINISTIC')
