"""Frozen O2 instance lists (channel pairs, nm). Drawn once with random.Random(20261020) from
lam1 in 1230..1350 step 10, lam1 - lam2 in {+-20, +-30, +-40, +-60}, lam2 in [1220, 1370].
No test pair appears in the archive in either order, so the mirror augmentation never hands a
test instance its own solution. (1270, 1290), the invrs-gym default, is reserved for pilot
calibration and fidelity checks and is in neither list.
"""

ARCHIVE = [
    (1230, 1250), (1250, 1220), (1250, 1280), (1260, 1220), (1260, 1230), (1260, 1320),
    (1270, 1230), (1270, 1240), (1280, 1260), (1280, 1320), (1280, 1340), (1290, 1250),
    (1290, 1260), (1290, 1350), (1300, 1360), (1310, 1290), (1320, 1300), (1320, 1350),
    (1330, 1290), (1330, 1300), (1330, 1310), (1330, 1370), (1340, 1310), (1340, 1360),
]

TEST = [
    (1250, 1310), (1270, 1250), (1280, 1240), (1290, 1320),
    (1300, 1280), (1310, 1280), (1310, 1370), (1330, 1350),
]

PILOT = (1270, 1290)


def parse(text: str) -> tuple[float, float]:
    """'1250,1310' or '1250x1310' -> (1250.0, 1310.0)."""
    a, b = text.replace("x", ",").split(",")
    return float(a), float(b)


def tag(lam) -> str:
    return f"{int(lam[0])}x{int(lam[1])}"
