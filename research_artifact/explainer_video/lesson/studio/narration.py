"""Narration for the lesson. (id, chapter, text, gap_after_s, claims, kind)
kind: q = opening question, c = content, t = takeaway. Numbers are written the way they are spoken."""
VOICE = 'bm_george'
LANG = 'en-gb'
SPEED = 0.95

CUES = [
 # ---- 1 A RIPPLE IN SPACE
 ('q1', 1, "What are we actually trying to hear?", 0.5, '', 'q'),
 ('a1', 1, "When two black holes spiral together, they shake space itself. That ripple is a gravitational wave.", 0.35, 'STD', 'c'),
 ('a2', 1, "As it passes, space stretches one way and squeezes the other, back and forth.", 0.35, 'STD', 'c'),
 ('a3', 1, "By the time it reaches Earth, the stretch is far smaller than an atom.", 0.45, 'STD', 'c'),
 ('t1', 1, "So a detector has one job: notice a tiny change in length.", 0.9, '', 't'),
 # ---- 2 A CIRCUIT OF LIGHT
 ('q2', 2, "How do you measure a change that small?", 0.4, '', 'q'),
 ('b1', 2, "With light. A beam splitter sends a laser beam down two arms.", 0.3, 'STD', 'c'),
 ('b2', 2, "Mirrors send the beams back, and they meet, set up to cancel: darkness.", 0.3, 'STD', 'c'),
 ('b3', 2, "Stretch one arm, squeeze the other, and they stop cancelling. A flicker reaches the detector.", 0.45, 'STD', 'c'),
 ('b4', 2, "Every part has settings: a mirror's reflectivity, its tuning, a laser's power. Each one is a knob.", 0.35, 'C01 C30', 'c'),
 ('b5', 2, "In the challenge, the parts sit on a hidden three by three grid, with about two hundred knobs.", 0.3, 'C01 C05 C07', 'c'),
 ('b6', 2, "Our algorithm gets four hours on each of ten unseen layouts. We submit the search, not a detector.", 0.45, 'C02 C03 C04', 'c'),
 ('t2', 2, "So a design is one setting for each of about two hundred knobs.", 0.9, 'C01', 't'),
 # ---- 3 WHAT BETTER MEANS
 ('q3', 3, "How do we tell a good design from a bad one?", 0.4, '', 'q'),
 ('c1', 3, "Every detector also picks up noise: random jitter that can hide a wave.", 0.3, 'STD', 'c'),
 ('c2', 3, "Noise differs by pitch, or frequency, so we draw it as a curve.", 0.35, 'C11', 'c'),
 ('c3', 3, "We compare it with Voyager, a strong reference design by human experts.", 0.3, 'C12', 'c'),
 ('c4', 3, "Below Voyager's curve means quieter: fainter waves can be heard.", 0.45, 'C12', 'c'),
 ('t3', 3, "So better means a lower noise curve than Voyager.", 0.9, '', 't'),
 # ---- 4 ONE NUMBER
 ('q4', 4, "But how do you rank two curves?", 0.4, '', 'q'),
 ('d1', 4, "The score checks fifty frequencies, from twenty hertz to five kilohertz.", 0.3, 'C10 C11', 'c'),
 ('d2', 4, "At each, it divides our noise by Voyager's and takes the log. Ten times noisier is plus one. Ten times quieter, minus one.", 0.35, 'C10', 'c'),
 ('d3', 4, "Zero means as quiet as Voyager.", 0.35, 'C12', 'c'),
 ('d4', 4, "Average the fifty, add a penalty for breaking a power limit, and that is the loss.", 0.35, 'C10 C14', 'c'),
 ('d5', 4, "This real design ends at plus zero point four four: almost three times noisier than Voyager.", 0.45, 'C16 C17', 'c'),
 ('t4', 4, "So each design gets one score, the loss. Lower is better.", 0.9, 'C04', 't'),
 # ---- 5 A LANDSCAPE OF SCORES
 ('q5', 5, "What happens to the score as we turn the knobs?", 0.4, '', 'q'),
 ('e1', 5, "Take one real design, and turn one knob: the tuning of one mirror. Each dot is one simulation.", 0.3, 'SIM-GRID', 'c'),
 ('e2', 5, "Join the dots, and you get a line: a valley, lowest where the optimizer left it.", 0.35, 'SIM-GRID', 'c'),
 ('e3', 5, "Turn a second knob too, all lasers together, and the line sweeps out a surface. Height is the loss. That is a loss landscape.", 0.35, 'SIM-GRID', 'c'),
 ('e4', 5, "Each corner of this mesh is one real simulation. A hundred and fifty four of them.", 0.45, 'SIM-GRID', 'c'),
 ('e5', 5, "But this design has a hundred and eighty four knobs: a hundred and eighty four directions. Nobody can draw that.", 0.35, 'C31', 'c'),
 ('e6', 5, "So every picture is a slice: two directions through one design, all other knobs held still.", 0.3, 'C23', 'c'),
 ('e7', 5, "Not a learned map, not a latent space. Just real knobs, two at a time.", 0.45, 'C23', 'c'),
 ('t5', 5, "So all settings and their scores form a landscape, and we see it in slices.", 0.9, 'C23', 't'),
 # ---- 6 WALLS
 ('q6', 6, "Can a knob go anywhere?", 0.4, '', 'q'),
 ('f1', 6, "No. A mirror reflects between none and all of the light. A tuning stays within plus or minus three hundred and sixty degrees.", 0.35, 'C30', 'c'),
 ('f2', 6, "Each limit is a wall. Our mirror's tuning sits just short of its wall.", 0.35, 'C30 SIM-GRID', 'c'),
 ('f3', 6, "There is also a power wall. Store more than three and a half megawatts in a mirror, and a penalty kicks in.", 0.35, 'C13 C14', 'c'),
 ('f4', 6, "In our slice, more laser power helps, right up to that wall. Past it, the penalty grows: ten percent more, and the design is worse than Voyager.", 0.45, 'SIM-GRID', 'c'),
 ('f5', 6, "Thirteen real designs, a hundred and seventeen simulations: ten percent more power, and every one breaks the limit.", 0.45, 'C41', 'c'),
 ('t6', 6, "So limits are walls, and the best designs press right against them.", 0.9, 'C38 C40', 't'),
 # ---- 7 WALKING DOWNHILL
 ('q7', 7, "How do you find low ground when you can't see the map?", 0.4, '', 'q'),
 ('g1', 7, "You walk downhill, blind, feeling only the slope under your feet. That slope is the gradient.", 0.3, 'STD', 'c'),
 ('g2', 7, "Step, simulate, feel again, repeat. That is optimizing.", 0.4, 'STD', 'c'),
 ('g3', 7, "But the start decides the end. Start here, and you roll into a small basin. Every direction is uphill: you are stuck.", 0.35, 'STD', 'c'),
 ('g4', 7, "Start there, and you reach a deep basin, behind a ridge.", 0.35, 'STD', 'c'),
 ('g5', 7, "And on a plateau, nearly flat, there is hardly any slope to follow.", 0.45, 'STD', 'c'),
 ('g6', 7, "Real landscapes are harsher. Nudge every mirror's reflectivity by a millionth, and the loss leaps from minus zero point three to plus four point five. Nudge every mass: nothing.", 0.4, 'SIM-FAM', 'c'),
 ('g7', 7, "And walk straight from one good design to a better one, and you climb a ridge in between.", 0.45, 'SIM-LINE', 'c'),
 ('t7', 7, "So optimizing means walking downhill, and the start decides which basin you reach.", 0.9, '', 't'),
 # ---- 8 THE METHODS
 ('q8', 8, "So which ways of walking did we test?", 0.4, '', 'q'),
 ('h1', 8, "Same landscape, different walkers. Random search jumps anywhere and keeps the best: four point eight.", 0.35, 'C50', 'c'),
 ('h2', 8, "Plain gradient descent, called Adam: one walker, one start. One point one.", 0.35, 'C51', 'c'),
 ('h3', 8, "N, the public recipe we built on, starts from donors: good designs borrowed from a library of thirty thousand. Then sixteen walkers go downhill.", 0.35, 'C53 C08', 'c'),
 ('h4', 8, "It reaches the nearest basin fast, and stays there: zero point one seven nine.", 0.4, 'C53 C88', 'c'),
 ('h5', 8, "Polishers take careful steps inside that basin. They gain thousandths.", 0.35, 'C54 C55', 'c'),
 ('h6', 8, "Shakers free stuck knobs or force big steps. Results scatter, and one deep design even loses its basin.", 0.35, 'C59 C60', 'c'),
 ('h7', 8, "Populations and restarts: no better.", 0.45, 'C64 C65 C66', 'c'),
 ('t8', 8, "So every method improved locally, and none reached a deeper basin.", 0.9, 'C63 C89', 't'),
 # ---- 9 WHAT THE DATA SAYS
 ('q9', 9, "So where do we stand?", 0.4, '', 'q'),
 ('i1', 9, "Pitch by pitch, eleven typical N designs sit on a plateau: about plus zero point four five above two hundred hertz.", 0.35, 'C80 C81', 'c'),
 ('i2', 9, "One design, on layout six, found a deep basin: minus zero point five seven.", 0.35, 'C80', 'c'),
 ('i3', 9, "A gap of one whole unit: ten times quieter. Perfect squeezed light could give half that, at most. Not polish: a different basin.", 0.4, 'C80 C82 C42', 'c'),
 ('i4', 9, "And the race is decided early. After fifteen minutes the winner is below zero. We are at plus zero point five.", 0.4, 'C84', 'c'),
 ('i5', 9, "Officially: round two, zero point one seven nine, rank ten of sixty. Round three, the same score, rank seventeen of sixty seven.", 0.45, 'C53', 'c'),
 ('t9', 9, "So we sit on a plateau, and the leaders reach a deeper basin, early.", 0.9, 'C80 C84', 't'),
 # ---- 10 RECAP
 ('q10', 10, "So what did we learn, and what comes next?", 0.4, '', 'q'),
 ('j1', 10, "Tiny lengths, measured with light. Knobs shape a noise curve, and the curve becomes one score.", 0.3, '', 'c'),
 ('j2', 10, "The scores form a landscape with walls. Optimizers walk downhill, and the start decides the basin.", 0.3, '', 'c'),
 ('j3', 10, "Everything we tried polishes the basin it starts in. So the next lever is the start.", 0.35, 'C91', 'c'),
 ('j4', 10, "Our newest probe agrees: a wider pool of starts beats N's own picks.", 0.35, 'C69', 'c'),
 ('j5', 10, "Final deadline: October fifteenth, anywhere on Earth.", 0.45, 'C09', 'c'),
 ('t10', 10, "Find the deep basin first, by starting smarter.", 2.0, 'C89 C91', 't'),
]
CHAPTERS = {
 1: ('01', 'A ripple in space', 'What are we trying to hear?', 'A detector has one job: notice a tiny change in length.'),
 2: ('02', 'A circuit of light', 'How do you measure a change that small?', 'A design is one setting for each of ~200 knobs.'),
 3: ('03', 'What “better” means', 'How do we tell a good design from a bad one?', 'Better = a lower noise curve than Voyager.'),
 4: ('04', 'One number', 'How do you rank two curves?', 'Each design gets one score, the loss. Lower is better.'),
 5: ('05', 'A landscape of scores', 'What happens to the score as we turn the knobs?', 'All settings + their scores = a landscape. We see it in 2-D slices.'),
 6: ('06', 'Walls', 'Can a knob go anywhere?', 'Limits are walls. The best designs press against them.'),
 7: ('07', 'Walking downhill', 'How do you find low ground without a map?', 'Optimizing = walking downhill. The start decides the basin.'),
 8: ('08', 'The methods we tried', 'Which ways of walking did we test?', 'Every method improved locally. None reached a deeper basin.'),
 9: ('09', 'What the data says', 'So where do we stand?', 'We sit on a plateau. The leaders reach a deeper basin, early.'),
 10: ('10', 'Recap & next', 'What did we learn, and what comes next?', 'Next: find the deep basin first, by starting smarter.'),
}
SHORT = {1: 'tiny length change', 2: '~200 knobs', 3: 'lower curve = better', 4: 'one score, lower = better',
         5: 'scores form a landscape', 6: 'limits are walls', 7: 'walk downhill; start decides', 8: 'local gains only',
         9: 'plateau vs deep basin', 10: 'start smarter'}
