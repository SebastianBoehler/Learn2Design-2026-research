"""Frozen protocol and historical source identities for EXP-078."""

from __future__ import annotations


EXPERIMENT = "EXP-078-action-aligned-landscape"
OPTIMIZER_SEED = 65101
TOPOLOGY_SEEDS = (173, 174, 175, 176, 177)
MAX_EVALS = 15
MAX_SECONDS = 900

# These bind the five restored centers to EXP-065's frozen public artifacts.
ROWS = {
    173: ("41c196e9c2400086b5618bc7f89961480e00856d57ad9ef7acfdedf4b571bf31", "025ffe05129688edc60813b0047c32126f15f5e26f9675ca746473d0fc2a1be9"),
    174: ("b5ace79732e6f2b904d7c8e092ca9f654ea2c095140ca0db7745bbaf90e8d6c1", "0a5ec0741bbfa6831d9569a4cdb13b83bd813f5a406c71c47897e69f76e149d7"),
    175: ("5de117f8800af70d2aafeb8f448b6f8e7ef2053563908a734af8e4e6c36f67ca", "9cfda7bed7865d6f9de4be4583e87e9d2afbc81aea48cdae8ec1b7aca5a07c30"),
    176: ("432e59cfc5fbe2730416595cc1afa54e2b13640d008ac377fbce722cf831a419", "becf58c0ce881d084d3654588956089bf622a2e6139bd1b14fe86a6b591cce92"),
    177: ("b9c444d26ef673f92c6b06c2613c244ca644c98deb0ca78b23aacc8a994a1d5a", "f8c1a8fabd60142c4cef6adc00067d7eeffb57b7b98d3ecd985c7c107cc5b738"),
}


def row(topology_seed: int) -> dict[str, object]:
    if topology_seed not in ROWS:
        raise ValueError(f"topology {topology_seed} is outside the frozen protocol")
    base, rescue = ROWS[topology_seed]
    return {"base_hash": base, "expected_rescue_hash": rescue}
