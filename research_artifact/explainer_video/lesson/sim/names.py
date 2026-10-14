"""Dump the case-6 optimization_pairs (knob names) for the 'a design is a list of numbers' visual. Local CPU only."""
import json
from common import Prob
p = Prob('w6-c5-N')
json.dump([[str(q[0]), str(q[1])] for q in p.pairs], open('case6_pairs.json', 'w'), indent=0)
print(len(p.pairs), p.pairs[:14])
