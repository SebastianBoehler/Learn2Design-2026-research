import sys, skia
fs = sys.argv[2:]; out = sys.argv[1]
imgs = [skia.Image.open(f) for f in fs]
tw, th = 960, 540; cols = 2; rows = (len(imgs) + 1) // 2
s = skia.Surface(tw * cols, th * rows)
with s as c:
    for k, im in enumerate(imgs):
        r, q = divmod(k, cols); c.drawImageRect(im, skia.Rect.MakeXYWH(q * tw, r * th, tw, th), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
s.makeImageSnapshot().save(out, skia.kPNG)
