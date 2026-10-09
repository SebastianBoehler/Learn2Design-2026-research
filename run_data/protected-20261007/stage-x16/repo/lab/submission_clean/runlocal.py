"""Official upstream validator with --run-local on one package ZIP (GPU job); writes a JSON row.

    python -m lab.submission_clean.runlocal --validator V --zip Z --seconds 14400 --out result.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from .equivalence import run_validator


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--validator', type=Path, required=True)
    parser.add_argument('--zip', type=Path, required=True)
    parser.add_argument('--seconds', type=float, default=14400)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    row = run_validator(args.validator, args.zip, args.seconds)
    row.update(zip=str(args.zip), zip_sha256=hashlib.sha256(args.zip.read_bytes()).hexdigest(),
               validator_sha256=hashlib.sha256(args.validator.read_bytes()).hexdigest())
    args.out.write_text(json.dumps(row, indent=1))


if __name__ == '__main__':
    main()
