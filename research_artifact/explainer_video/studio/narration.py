"""Voiceover cues. (beat_id, offset_s from the beat's *effective* start, spoken text).
Spoken text is plain words (numbers spelled out) so TTS pronunciation is deterministic."""
VOICE = 'af_heart'      # Kokoro-82M v1.0, American English, warm/neutral (grade-A voice)
SPEED = 1.0
CUES = [
    ('ripple',    0.3, "A passing gravitational wave stretches space, by an unimaginably tiny amount."),
    ('detector',  0.4, "Detectors catch it with two long arms, at right angles."),
    ('detector',  3.6, "The stretch unbalances the arms, and a flicker of light leaks out."),
    ('noise',     0.5, "Every design has a noise floor."),
    ('noise',     2.8, "In this sketch, lower is quieter, and Voyager is the benchmark."),
    ('score',     0.4, "Divide by Voyager, and the score becomes elevation."),
    ('score',     3.7, "Average it across fifty frequencies."),
    ('score',     5.8, "This run: about plus zero point four four. Lower is better."),
    ('knobs',     0.5, "Each design has about two hundred knobs."),
    ('knobs',     3.3, "But you don't submit a design. You submit the search algorithm, with roughly four hours to run."),
    ('two',       0.4, "Same simulator. Two very different depths."),
    ("two",       4.3, "The plateau sits near plus zero point four five. Case six, near minus zero point five seven."),
    ('squeeze',   0.3, "That gap is about one. Even perfect squeezing recovers half a point, at most."),
    ('squeeze',   4.9, "Polish can't close it."),
    ('landscape', 0.9, "Picture the score as a landscape. The plateau runs sit in a shallow dip. The winning designs live in a different valley."),
    ('bet',       0.5, "The bet: an algorithm that finds the other valley, in four hours, before the October fifteenth deadline."),
]
# On-picture number reveals that get a soft tick: (beat_id, code-time lt where the value lands)
TICKS = [('two', 5.4, 'plateau +0.447'), ('two', 6.0, 'basin -0.569'), ('two', 6.6, 'gap 1.02')]
