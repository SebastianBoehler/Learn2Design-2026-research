#!/usr/bin/env python3
"""Review sheet: full-res stills of given cue ids at a fraction of each cue, tiled 2-up at 960 px.
usage: review.py OUT.png FRAC CUE [CUE ...]"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'studio'))
import skia
from film import frame
from timeline import CUE
from render import sheet
out, frac, cues = sys.argv[1], float(sys.argv[2]), sys.argv[3:]
ts = [CUE[c][0] + (CUE[c][1] - CUE[c][0]) * frac for c in cues]
sheet(ts, out, cols=2, labels=cues, thumbw=960)
