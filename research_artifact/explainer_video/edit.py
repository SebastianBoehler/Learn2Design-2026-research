#!/usr/bin/env python3
"""Edits CLI: trailer | loops | chapters | stills.
Trailers and loops are rendered from the film's own frames (studio/cuts.py); chapters are cut from the muxed master."""
import sys, os, argparse, subprocess, json, functools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'studio'))
import skia
import cuts
from timeline import CH_START, CH_END, FPS
from narration import CHAPTERS

def encode(out, fn, n, size, workers, crf=18):
    from multiprocessing import Pool
    w, h = size
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{w}x{h}', '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(workers) as pool:
        for k, buf in enumerate(pool.imap(fn, range(n), chunksize=4)):
            p.stdin.write(buf)
            if k % 300 == 0: print(f'{os.path.basename(out)} {k}/{n}', flush=True)
    p.stdin.close(); p.wait(); print(out, p.returncode)

def raw(img): return img.toarray(colorType=skia.kRGBA_8888_ColorType).tobytes()
def f_trailer(i): return raw(cuts.trailer_frame(i / FPS))
def f_loop(name, i): return raw(cuts.loop_frame(name, i / FPS))   # name bound via partial (spawned workers)

def mux(video, audio, out, extra=()):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', video, '-i', audio, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', *extra, out], check=True)
    print(out)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cmd'); ap.add_argument('--workers', type=int, default=8)
    ap.add_argument('--only', default=None); a = ap.parse_args()
    os.makedirs('out/edits', exist_ok=True); os.makedirs('out/blog', exist_ok=True)
    if a.cmd == 'trailer':
        encode('out/edits/trailer-16x9-silent.mp4', f_trailer, int(cuts.trailer_total() * FPS), (1920, 1080), a.workers)
    elif a.cmd == 'loops':
        for name, (cue, off, dur) in cuts.LOOPS.items():
            if a.only and a.only not in name: continue
            encode(f'out/blog/loop-{name}.mp4', functools.partial(f_loop, name), int(dur * FPS), (1920, 1080), a.workers, crf=20)
            cuts.loop_frame(name, dur * 0.8).save(f'out/blog/loop-{name}.jpg', skia.kJPEG)
    elif a.cmd == 'chapters':
        master = 'out/learn2design-lesson-16x9.mp4'
        for ch in sorted(CH_START):
            t0, t1 = CH_START[ch], CH_END[ch]
            slug = CHAPTERS[ch][1].lower().replace('“', '').replace('”', '').replace(' ', '-').replace('&', 'and')
            out = f'out/blog/chapter-{ch:02d}-{slug}.mp4'
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{t0:.3f}', '-to', f'{t1:.3f}', '-i', master,
                            '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k',
                            '-af', f'afade=t=in:d=0.4,afade=t=out:st={t1 - t0 - 0.8:.3f}:d=0.8', '-movflags', '+faststart', out], check=True)
            print(out)
    elif a.cmd == 'stills':
        for nm, fn, T in (('trailer', cuts.trailer_frame, (1.6, 10, 30, 48, 58)),):
            for t in T: fn(t).save(f'out/edits/{nm}-{t:05.1f}.png', skia.kPNG)
        print('stills')

if __name__ == '__main__':
    main()
