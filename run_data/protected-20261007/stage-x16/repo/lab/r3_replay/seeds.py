"""Official retired Round 3 seed pairs and published per-case finals (upstream 1dc4d6e).

Source: run_data/official_round3/1dc4d6e7d0ff/round3/{seeds.csv,participants/*/runs.csv}.
These topologies are retired; using them as a local benchmark encodes no hidden case.
"""

R3_SEEDS = (
    (98591154, 1791403674), (650941223, 887131975), (1211049875, 1078728795),
    (1363760596, 1142570359), (1795982962, 398006495), (196619468, 773385860),
    (239637960, 1603749681), (1410548495, 872722144), (791199028, 1571924013),
    (1082220220, 687175312),
)

# Exact 240-minute official finals, cases 1..10.
R3_FINALS = {
    'judewallis': (-.618, -.544, -.596, -.616, -.313, -.514, -.557, -.681, -.568, -.396),
    'giannischalk': (-.485, -.447, -.510, -.484, -.325, -.449, -.460, -.418, -.404, -.455),
    'seament': (-.284, -.273, -.362, -.121, -.245, -.688, -.376, .132, .016, -.181),
    's_boehler': (.332, .273, .343, .334, .410, -.315, .164, .252, -.198, .197),
}

# Published 30/60-minute values are conservative upper bounds (true best <= value).
R3_CHECKPOINTS = {
    'judewallis': {30: (-.157, .168, -.187, -.322, -.189, -.258, -.439, -.343, -.550, -.114),
                   60: (-.443, -.104, -.187, -.403, -.189, -.368, -.449, -.656, -.550, -.155)},
    's_boehler': {30: (.490, .551, .449, .480, .463, .184, .514, .425, .528, .415),
                  60: (.480, .454, .423, .462, .447, -.209, .494, .420, .517, .414)},
}
