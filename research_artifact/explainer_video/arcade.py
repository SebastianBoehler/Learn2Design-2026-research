#!/usr/bin/env python3
"""Ball-game trailer CLI (the method as a ball game on a loss landscape).  still T.. | sheet | video | mux
CUT=full (default) or CUT=method (leaves out the embargoed post-competition beats 'speed' and 'worlds').
usage: CUT=method arcade.py video --workers 3"""
import os, sys, argparse, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'studio'))
import skia
import arcade_script as S
from arcade_beats import frame

FPS = 30

def _raw(t): return frame(t).toarray(colorType=skia.kRGBA_8888_ColorType).tobytes()

def video(out, workers, size):
    from multiprocessing import Pool
    n = int(S.TOTAL * FPS)
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '1920x1080', '-r', str(FPS), '-i', '-',
           '-vf', f'scale={size}:flags=lanczos', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(workers) as pool:
        for k, buf in enumerate(pool.imap(_raw, [i / FPS for i in range(n)], chunksize=4)):
            p.stdin.write(buf)
            if k % 150 == 0: print(f'frame {k}/{n}', flush=True)
    p.stdin.close(); p.wait(); print(out, p.returncode)

def sheet(out, cols=4, tw=480):
    ts = [t0 + (t1 - t0) * f for b, t0, t1 in S.BEATS for f in (0.25, 0.6, 0.92)]
    th = tw * 9 // 16; rows = (len(ts) + cols - 1) // cols
    surf = skia.Surface(cols * tw, rows * th)
    with surf as c:
        for k, t in enumerate(ts):
            r, q = divmod(k, cols)
            c.drawImageRect(frame(t), skia.Rect.MakeXYWH(q * tw, r * th, tw, th), skia.SamplingOptions(skia.FilterMode.kLinear))
    surf.makeImageSnapshot().save(out, skia.kPNG); print(out)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('cmd'); ap.add_argument('t', nargs='*', type=float)
    ap.add_argument('-o', default=None); ap.add_argument('--workers', type=int, default=3); ap.add_argument('--size', default='1280:720')
    a = ap.parse_args(); os.makedirs('out/arcade', exist_ok=True)
    tag = S.cut()
    if a.cmd == 'still':
        for t in a.t: frame(t).save(a.o or f'out/arcade/{tag}-{t:05.2f}.png', skia.kPNG); print(t)
    elif a.cmd == 'sheet': sheet(a.o or f'out/arcade/sheet-{tag}.png')
    elif a.cmd == 'video': video(a.o or f'out/arcade/{tag}-silent.mp4', a.workers, a.size)
    elif a.cmd == 'beats':
        for b, t0, t1 in S.BEATS: print(f'{b:9s} {t0:6.2f} {t1:6.2f}')
        print('total', round(S.TOTAL, 2))
