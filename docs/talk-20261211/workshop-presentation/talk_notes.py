"""Spoken notes for the 22-slide cut (Dec 10), keyed by the start of each main slide's claim. About 1,850 words, ~13 min."""

NOTES = {
    "cover": "Hi, I'm Sebastian, a master's student in Tübingen. Three parts: what the challenge is and why it's hard, the method "
             "we submitted and where it lost, and what we built after the deadline, a faster solver, a better early search, and a "
             "tool for coding agents.",
    "Design a detector": "The task is to design the optics of a gravitational-wave detector. Lasers, mirrors, beamsplitters and arms "
             "that are kilometres long. The quieter it is, the farther away we hear two black holes merge. Each design has about two "
             "hundred settings, like how much light a mirror reflects, where exactly it sits, how heavy it is, the laser power and the "
             "squeezing. The rules: ten grids our method has never seen, four hours each on one GPU, the mean loss decides, and no "
             "mirror may carry more than 3.5 megawatts.",
    "The loss says": "Every design gives one noise curve. We compare it with Voyager, a proposed LIGO upgrade, at 50 frequencies from "
             "20 hertz to 5 kilohertz, on a log scale, and take the average. Zero means as good as Voyager, minus one means ten times "
             "quieter everywhere. This design gets minus 0.78, on a grid our method had never seen.",
    "Our first idea": "We come from 3D modelling and game engines, so we looked at this as a landscape. Every combination of the 200 "
             "settings is a point, the loss is its height, and we want the deepest point. Our first idea was a water solver like in a "
             "game. Pour water over the whole landscape and it flows to the lowest points on its own. The catch is the cost. The water "
             "needs the height at every point it touches, and every height is a full simulation of the detector.",
    "Why not just compute": "So why not compute every point? Even with ten values per setting that's ten to the two hundred "
             "combinations. In an official four-hour run our submitted method made about 110,000 evaluations, each one a full simulation. "
             "That's the bottleneck, how many evaluations we can afford.",
    "And the deep valleys": "Adam is good at rolling to the bottom of a valley. The hard part is finding one, and here's why. We take "
             "one of our deepest designs and move a single mirror along the beam, nothing else. It only beats Voyager inside a window "
             "about six picometres wide, way smaller than an atom. The light bounces back and forth in the arm and the laser adds a "
             "bit on every pass. Like pushing a swing: if every push comes at the right moment it builds up huge, if the timing is off "
             "the pushes cancel out. Here the timing is set by where the mirrors sit. That's what we call a lock. And our designs are "
             "even pickier than that build-up. About 80 percent of the tunings in our deep designs sit on a lock.",
    "Everything we did": "Everything else in this talk comes back to one thing. Like profiling a frame in a game engine, almost all of "
             "the four hours goes into simulations. So there are four things we can do. Start where the valleys already are. Explore "
             "many at once and drop the weak ones early. Make each evaluation faster. And make each evaluation cheaper. The first two are what we "
             "submitted, the last two came after the deadline.",
    "Our submitted method": "Here's the submitted method end to end. A library of designs from earlier runs. We copy them onto the new grid, "
             "that's 219 starts. A tournament of short Adam runs keeps 16. They go downhill side by side, from 80 minutes the best one or two "
             "get the GPU, and from three hours the best one plus a copy of it. Let's go through it.",
    "Steps 1 and 2": "During the challenge we kept every good design our runs found, 278 designs from 75 grids, most of them also turned "
             "by 90, 180 and 270 degrees. When a new grid arrives, we copy the settings of every part that sits in the same place, "
             "shown in red. Like dropping finished tiles into the same slots on a new map. The rest starts from defaults. Where a lock "
             "sits doesn't depend on the arm length, so a copied mirror usually lands right back on its lock. We keep the 203 most promising copies, "
             "plus 16 random starts as a control, 219 in total.",
    "Step 3 is": "Step three is a tournament, successive halving if you know the term. All 219 get 20 Adam steps, the best 96 get 30 "
             "more, the best 32 another 40, and the best 16 go on. Copies start much deeper than random starts, because a copy brings its locks along, so it starts inside a deep valley and Adam "
             "only has to go downhill.",
    "In steps 4 to 6": "The 16 survivors run side by side on the GPU, as two teams of eight. If a team stops improving for about twelve "
             "minutes, its three worst runs are replaced by new designs from the library, with a bit of noise so they land somewhere "
             "new. From 80 minutes, once a run beats Voyager, the best one or two get the whole GPU. From three hours the best run keeps going next to a copy whose step "
             "size slowly shrinks, so it settles into the bottom. The better one is our answer.",
    "Deep designs run": "So what does a deep design do? Same design as at the start, drawn the way the organisers draw detectors, not to "
             "scale. Eleven of these lines are four-kilometre arms, and the width shows how much light each one carries. Two things "
             "matter. The lasers put in about 120 watts, and the two thickest arms build that up to the 3.5 megawatt limit. Every deep design we checked runs at least two arms above 3 megawatts. And a pair "
             "of tiny ten-gram mirrors carry almost a megawatt. The light pushes them around, and that boosts the signal much more than "
             "the noise. Make them heavy and every design gets a lot worse.",
    "We came 13th": "Officially we came 13th of 110, with minus 0.42, so better than Voyager on average, and every run was still "
             "improving at the end. The leaders got to about minus 0.9. When the official curves came out we saw where we lost. After "
             "15 minutes second and third place were already near minus 0.86, first place got there within two hours, and we were still worse than Voyager. After that we only close the "
             "gap slowly. So they find deep valleys very early.",
    "The screening used": "Why? The screening needs about 8,500 evaluations. In our H100 reruns that's eleven minutes, and the official "
             "runs were slower, so there it was probably closer to eighteen. All that before any run gets real compute. The cost of an evaluation again. We took two things from this. Find valleys "
             "earlier. And since the leaders also ended deeper, look wider. That's what we worked on after the deadline.",
    "After the deadline": "Everything from here is after the deadline, on our own GPUs. Every evaluation is a simulation, so we wrote our own "
             "solver for the same physics as Differometor, the challenge's simulator. It agrees to one part in ten thousand and gets "
             "thirteen times more evaluations in our reruns, 2.6 million in four hours instead of 200,000. With nothing else changed, our submitted method "
             "goes from minus 0.42 to minus 0.58, better on all ten grids.",
    "Our solver is faster": "Here's the solver next to Differometor and Finesse, the standard tool in the field. On the challenge grid "
             "a gradient takes about 10 milliseconds instead of 200, and we batch around 190 designs per second, where Differometor "
             "manages 10. It needs about twenty times less memory, and it agrees with Finesse to about fifteen digits. That matters to "
             "us, because it lowers the hardware you need for this kind of research. But speed alone doesn't close the gap early on, "
             "so we also needed a better global search.",
    "Like a low poly": "Here the game engine background helped again. Games draw far-away objects in low poly, with fewer faces, "
             "and it still looks right. We do the same with the noise curve and measure it at 10 frequencies instead of 50. Every "
             "evaluation costs a fifth, and the rough loss ranks designs almost exactly like the full one, "
             "with a rank correlation of at least 0.99.",
    "We search with the rough": "Here's how the search uses it, as a schematic. We start from the copied designs, and the search runs "
             "on the rough loss, that's the coarse mesh, with a full step every now and then. Runs that get stuck high are stopped and restarted next to the "
             "best. Once a run sits in a deep valley, the small differences matter, so there we check it on all 50 frequencies, the "
             "fine mesh. The mesh shows how precisely we measure, not how many points we visit. After 30 minutes that's 0.12 deeper "
             "on all ten official grids, and on grids neither method had seen, it was deeper on nine of ten.",
    "With all of this": "On top of coarse first, the change that helped most writes every tuning onto its lock before the search starts. We call it "
             "resonance completion. It's worth about 0.05. Put together, the faster solver, coarse first and resonance completion get to minus 0.74 at four "
             "hours, over eight runs, and every one of them would place fifth. On 95 new grids, one run each, the median is minus 0.72. It's "
             "not apples to apples, the leaders would gain from a faster solver too.",
    "Left alone": "We used coding agents a lot in this challenge, also to learn the physics. With Claude Code and Codex we noticed they "
             "box themselves in. An early decision turns into a rule, and they stop exploring. So we measured it. Left alone for 20 "
             "rounds, one agent spent 12 of them on screening races and tried only 4 of the 14 method families we listed. Generative "
             "models, surrogates, physics-built starts, never touched. When we handed it a new family each round it covered twelve, "
             "but found no better mechanism. In a second run the agent spread wider, and that's where coarse first came from. So breadth alone isn't enough. The agent has to see whether an idea reaches a new valley "
             "or only polishes the old one.",
    "We gave existing": "We didn't build our own agent. Claude Code and Codex are already good, what they miss is a way to see what's "
             "going on. So we built lab, a command line tool any harness can drive. It runs methods on our GPUs, logs every "
             "evaluation, and each command answers a question agents kept getting wrong. Is the gain real? score runs a control next "
             "to the idea and compares with rerun noise. Does it last? score --at, because most ideas that led at five minutes were "
             "gone by twenty. New valley or just polish? basins compares where the light flows. atlas maps all the valleys found so "
             "far, and review warns when an agent is stuck on one idea.",
    "What do the leaders": "That leaves the question we'd most like to discuss. We've never seen the leaders' designs, only their score "
             "per grid. Each pair of dots is one grid, placed by how many circulator cells it has. With few circulators we lose the "
             "most, while first place is deep everywhere. More polishing and more donors didn't close that. Our guess is they found a "
             "family of designs that works without circulators. If you have ideas, come talk to us.",
    "We publish the whole": "We care about reproducibility. A recent paper on agent-native research artifacts found that agents "
             "answer questions about a project much better from the whole artifact, code, logs and evidence, than from the paper alone, and that failure traces speed up follow-up work. So we publish the whole lineage. 161 "
             "experiments and ideas, the newest ones with parent, hypothesis and verdict. 52 dead ends, each with why it failed. "
             "Over 3,000 run results tied to the exact code. With an AGENTS.md at the top, a coding agent can open the repo and pick up "
             "any branch.",
    "Three things": "Three things to take home. Good designs sit in very narrow locks, so start from designs that already work, the race "
             "is decided early. The bottleneck is global search, not going downhill. A faster solver and a cheaper loss give more evaluations "
             "in the first minutes, but the leaders still find deeper valleys. And agents need a way to check themselves, to notice "
             "noise, polishing, and when they've stopped exploring. Everything, dead ends included, goes public after the embargo. "
             "Thanks!",
}
