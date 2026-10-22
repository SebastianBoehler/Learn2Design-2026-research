#!/usr/bin/env python3
"""Approach explainer CLI (~3 min).  beats | still T.. | sheet | video | recap (4K closing still)
CUT=full (default) or CUT=method (leaves out the embargoed post-competition beat 'after').
Then: approach_audio.py OUT.wav and an ffmpeg mux (see README)."""
import os, sys, argparse, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'studio'))
import skia
import ap_script as S
from ap_film import frame

FPS = 30

def _raw(t): return frame(t).toarray(colorType=skia.kRGBA_8888_ColorType).tobytes()

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('cmd'); ap.add_argument('t', nargs='*', type=float)
    ap.add_argument('--workers', type=int, default=3); ap.add_argument('--size', default='1280:720'); ap.add_argument('-o', default=None)
    a = ap.parse_args(); os.makedirs('out/approach', exist_ok=True); tag = S.cut()
    if a.cmd == 'beats':
        for b, t0, t1 in S.BEATS: print(f'{b:10s} {t0:6.1f} {t1:6.1f} {t1 - t0:5.1f}')
        print('total', round(S.TOTAL, 1))
    elif a.cmd == 'recap':                                  # the closing slide as a 4K still for the repo
        b, t0, t1 = S.BEATS[-1]; out = a.o or 'stills/approach-recap-drop-wide.png'
        os.makedirs(os.path.dirname(out), exist_ok=True)
        frame(t1 - 0.05, scale=2, captions_on=False, fades=False).save(out, skia.kPNG); print(out)
    elif a.cmd == 'still':
        for t in a.t: frame(t).save(f'out/approach/{tag}-{t:06.2f}.png', skia.kPNG); print(t)
    elif a.cmd == 'sheet':
        ts = [t0 + (t1 - t0) * f for b, t0, t1 in S.BEATS for f in (0.3, 0.7, 0.95)]
        tw, th, cols = 480, 270, 6; rows = (len(ts) + cols - 1) // cols; surf = skia.Surface(cols * tw, rows * th)
        with surf as c:
            for k, t in enumerate(ts):
                r, q = divmod(k, cols)
                c.drawImageRect(frame(t), skia.Rect.MakeXYWH(q * tw, r * th, tw, th), skia.SamplingOptions(skia.FilterMode.kLinear))
        out = a.o or f'out/approach/sheet-{tag}.png'; surf.makeImageSnapshot().save(out, skia.kPNG); print(out)
    elif a.cmd == 'video':
        from multiprocessing import Pool
        n = int(S.TOTAL * FPS); out = a.o or f'out/approach/{tag}-silent.mp4'
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '1920x1080', '-r', str(FPS),
                              '-i', '-', '-vf', f'scale={a.size}:flags=lanczos', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20',
                              '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
        with Pool(a.workers) as pool:
            for k, buf in enumerate(pool.imap(_raw, [i / FPS for i in range(n)], chunksize=4)):
                p.stdin.write(buf)
                if k % 300 == 0: print(f'frame {k}/{n}', flush=True)
        p.stdin.close(); p.wait(); print(out, p.returncode)
