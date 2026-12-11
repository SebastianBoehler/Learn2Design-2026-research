"""Rung lists must survive the trip through sbatch --export, which splits on ','."""
import pytest

from lab.agentkit import runs as RU
from lab.valley.runner import parse_rungs


def test_colon_and_comma_rungs_agree():
    assert parse_rungs("2000:4000:8000:16000") == parse_rungs("2000,4000,8000,16000") == (2000, 4000, 8000, 16000)
    assert parse_rungs("none") == ()


def test_submit_refuses_comma_flags():
    with pytest.raises(SystemExit, match="must not contain ','"):
        RU.submit("i075", stage="r4", flags="--rungs 2000,4000", dry=True)
