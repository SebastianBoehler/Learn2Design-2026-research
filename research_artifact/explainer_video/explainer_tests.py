#!/usr/bin/env python3
"""Approach explainer, look test: every test scene twice, in direction A (flat diagram) and B (tabletop model), silent,
scratch narration as captions.  usage: explainer_tests.py video|sheet [--workers 3]"""
import os, sys, argparse, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'studio'))
import skia
from core import text, argb, STONE, INK, clamp
import ex_scenes as S, ex_flat, ex_table

FPS = 30
LOOKS = (('A · flat diagram', ex_flat), ('B · tabletop model', ex_table))
SHOTS = [(name, fn, dur, tag, mod) for name, fn, dur in S.SCENES for tag, mod in LOOKS]
TOTAL = sum(s[2] for s in SHOTS)

def frame(t):
    t0 = 0.0
    for k, (name, fn, dur, tag, mod) in enumerate(SHOTS):
        if t < t0 + dur or k == len(SHOTS) - 1: break
        t0 += dur
    lt = t - t0; img = mod.render(fn(lt), lt)
    s = skia.Surface(1920, 1080)
    with s as c:
        c.drawImage(img, 0, 0)
        text(c, tag, 1860, 60, 'sans', 30, STONE, align='right')               # test-cut label only
        f = min(clamp(lt / 0.3), clamp((dur - lt) / 0.3))
        if f < 1: c.drawRect(skia.Rect.MakeWH(1920, 1080), skia.Paint(Color=argb(INK, 1 - f)))
    return s.makeImageSnapshot()

def _raw(t): return frame(t).toarray(colorType=skia.kRGBA_8888_ColorType).tobytes()

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('cmd'); ap.add_argument('--workers', type=int, default=3)
    a = ap.parse_args(); os.makedirs('out', exist_ok=True)
    if a.cmd == 'video':
        from multiprocessing import Pool
        n = int(TOTAL * FPS); out = 'out/explainer-tests-AB.mp4'
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '1920x1080', '-r', str(FPS),
                              '-i', '-', '-vf', 'scale=1280:720:flags=lanczos', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21',
                              '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
        with Pool(a.workers) as pool:
            for k, buf in enumerate(pool.imap(_raw, [i / FPS for i in range(n)], chunksize=4)):
                p.stdin.write(buf)
                if k % 300 == 0: print(f'frame {k}/{n}', flush=True)
        p.stdin.close(); p.wait(); print(out, p.returncode)
    elif a.cmd == 'sheet':
        ts, t0 = [], 0.0
        for name, fn, dur, tag, mod in SHOTS:
            ts += [t0 + dur * f for f in (0.3, 0.62, 0.92)]; t0 += dur
        tw, th = 640, 360; surf = skia.Surface(6 * tw, 3 * th)
        with surf as c:
            for k, t in enumerate(ts):
                shot, j = divmod(k, 3); scene, look = divmod(shot, 2)
                c.drawImageRect(frame(t), skia.Rect.MakeXYWH((look * 3 + j) * tw, scene * th, tw, th), skia.SamplingOptions(skia.FilterMode.kLinear))
        surf.makeImageSnapshot().save('out/explainer-tests-AB-sheet.png', skia.kPNG); print('sheet')
