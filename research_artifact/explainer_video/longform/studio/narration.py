"""Narration cues for the longform film. (id, chapter, text, gap_after_s, claims).
Numbers are written the way they should be spoken; exact values live on screen."""
VOICE = 'bm_george'
LANG = 'en-gb'
SPEED = 0.95

CUES = [
 # ---- 1 THE CHALLENGE
 ('a1', 1, "Somewhere in a hidden layout of lasers and mirrors, there are about two hundred knobs.", 0.4, 'C01 C05'),
 ('a2', 1, "Set them well, and a gravitational-wave detector gets quieter than the best human design.", 0.45, 'C12'),
 ('a3', 1, "Our algorithm gets four hours on each of ten unseen layouts. Lower is better.", 0.45, 'C03 C04'),
 ('a4', 1, "We don't submit a detector. We submit the search.", 1.4, 'C02'),
 # ---- 2 ONE DESIGN, ONE NUMBER
 ('b1', 2, "One setting of every knob goes in. Out comes a noise curve: how faint a ripple the detector can hear, at each pitch.", 0.4, 'C06'),
 ('b2', 2, "The score samples fifty pitches, from twenty hertz to five kilohertz.", 0.3, 'C10 C11'),
 ('b3', 2, "At each, it divides our noise by Voyager's, the reference design, and takes the log.", 0.3, 'C10'),
 ('b4', 2, "Zero means Voyager. Below zero means quieter.", 0.4, 'C12'),
 ('b5', 2, "Average the fifty, add a penalty for excess light, and that's the loss.", 0.3, 'C10 C14'),
 ('b6', 2, "This run ends at plus zero point four four: almost three times noisier than Voyager.", 0.4, 'C16 C17'),
 ('b7', 2, "One design in, one number out. That's all an optimizer ever sees.", 1.4, 'C20'),
 # ---- 3 FROM NUMBERS TO A LANDSCAPE
 ('c1', 3, "So where do landscapes come from? There's no hidden map, and no learned latent space.", 0.4, 'C23'),
 ('c2', 3, "Take one real design, and walk from it in one direction: all lasers up or down together.", 0.3, 'C41'),
 ('c3', 3, "Each dot is one full simulation.", 0.4, 'C20 C41'),
 ('c4', 3, "Add a second direction, fill a grid, and stack the losses as height. Terrain.", 0.3, 'C22'),
 ('c5', 3, "But only a slice: two directions, out of about two hundred.", 0.4, 'C23'),
 ('c6', 3, "And costly: a sixty-four by sixty-four slice is four thousand simulations, for one picture.", 1.4, 'C21 C22'),
 # ---- 4 TWO HUNDRED DIMENSIONS
 ('d1', 4, "The knobs differ. Reflectivities, tunings, masses, lengths, lasers, squeezers: each on its own scale, inside its own fence.", 0.4, 'C30 C31'),
 ('d2', 4, "Some directions are cliffs. Nudge every mirror's reflectivity by one part in a million, and the loss jumps from minus zero point three to plus four point five.", 0.3, 'C27 SIM-FAM'),
 ('d3', 4, "Others are flat: the same nudge to every mass changes nothing. Curvature here spans more than twenty orders of magnitude.", 0.3, 'C27 SIM-FAM C33 C34'),
 ('d4', 4, "No single step size fits both.", 0.45, 'C44'),
 ('d5', 4, "Then the fences. Optimizers squash each knob through a sigmoid, so a knob pressed against its bound freezes.", 0.3, 'C26 C37'),
 ('d6', 4, "And the power wall: three and a half megawatts per coated mirror. Our designs press right against it.", 0.3, 'C13 C40'),
 ('d7', 4, "Ten percent more laser, and every retained design breaks it.", 0.4, 'C41'),
 # ---- 5 THE METHODS
 ('e1', 5, "So how did we search? Here is every method we tested, on one map.", 0.4, ''),
 ('e2', 5, "Random search scatters points with no memory: four point eight.", 0.3, 'C50'),
 ('e3', 5, "Plain Adam rolls downhill from one start: one point one.", 0.4, 'C51 C52'),
 ('e4', 5, "Then N, the public rank-four recipe: borrowed designs, a thousand screened starts, sixteen Adam chains.", 0.3, 'C53 C08'),
 ('e5', 5, "It finds the nearest valley fast, and stays there. Round two: zero point one seven nine.", 0.45, 'C53 C88'),
 ('e6', 5, "Polish it? Quasi-Newton gains thousandths. Newton steps with true curvature are rarely accepted.", 0.3, 'C54 C55'),
 ('e7', 5, "Slide along the power wall: nothing. Pin the squeezers at ten decibels: the optimizer decouples them.", 0.45, 'C57 C61'),
 ('e8', 5, "So shake it instead. Unfreeze the stuck knobs, and outcomes scatter. Case six loses its deep valley.", 0.3, 'C59'),
 ('e9', 5, "Force tunings into even steps, and the resonances die: plus three point seven.", 0.3, 'C60'),
 ('e10', 5, "Gradient-assisted evolution lost its gradients to invalid numbers. Restarts and structural moves: a wash.", 0.45, 'C66 C64 C65 C67'),
 ('e11', 5, "Every one of them moves the design locally. None changes the valley it's in.", 1.4, 'C63 C89'),
 # ---- 6 WHAT WE LEARNED
 ('f2', 6, "Pitch by pitch, a typical N design sits on a plateau: plus zero point four five in the mid band. Case six digs to minus zero point five seven.", 0.4, 'C80'),
 ('f3', 6, "A factor of ten: twice the half-unit a perfect ten-decibel squeezer could give. Not polish: structure.", 0.3, 'C80 C82'),
 ('f4', 6, "Plateau designs hit the power wall with a hundred watts of laser. The deep one uses six hundred.", 0.45, 'C83'),
 ('f5', 6, "The race is decided early. At fifteen minutes the winner is already below zero. N is at plus zero point five.", 0.4, 'C84'),
 ('f6', 6, "Round two: rank ten of sixty. Round three, the same score: rank seventeen of sixty-seven.", 1.4, 'C53'),
 # ---- 7 THE BET
 ('g1', 7, "So the bet is the start: which valley the first fifteen minutes enter.", 0.3, 'C89 C91'),
 ('g2', 7, "Our newest probe agrees: a wider pool of starts beats N's own choice.", 0.4, 'C69'),
 ('g3', 7, "The top three need a mean of about minus zero point two five.", 0.4, 'C90 C92'),
 ('g4', 7, "Final deadline: October fifteenth, anywhere on Earth.", 0.45, 'C09'),
 ('g5', 7, "Two hundred knobs. Four hours. Find the deep valley first.", 2.0, ''),
]
CHAPTERS = {1: ('01', 'The challenge'), 2: ('02', 'One design, one number'), 3: ('03', 'From numbers to a landscape'),
            4: ('04', 'Two hundred dimensions'), 5: ('05', 'The methods'), 6: ('06', 'What we learned'), 7: ('07', 'The bet')}
