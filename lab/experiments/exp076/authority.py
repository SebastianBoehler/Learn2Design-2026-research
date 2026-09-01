"""Immutable public-source and invocation authority for EXP-076."""

from __future__ import annotations

import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
UPSTREAM_HEAD = "39c337214a5e8452578e4945296d40e3cf9a1fb9"
OFFICIAL_NAADAM_COMMIT = "f2c791d5a1741b0db9127c96ba86b809e178f564"
OFFICIAL_NAADAM_BLOB = "9e44787942f6155db481bf6afefe490bdb387529"
PUBLIC_RECIPE_BLOB = "ad808a30cdb8ed93e9afdfe1355744d8885402ee"
OFFICIAL_SPEC_BLOB = "9683dcc3d37a20d51c0d7868f822bc9db53e69ea"
OFFICIAL_SPEC_SHA256 = "7aded42befb1144b9906992ba1bbddbd8694d5ef4cd84a46693ebb0606378ecf"
OFFICIAL_NAADAM_SHA256 = "4e999e7a27cec91ff8df0fd18b3ad61dbe17ca4a95ed7dcdadae5013ce032599"
PUBLIC_RECIPE_SHA256 = "9a2f876e14ffff21b7e6a69bceb1abca43a5bd6f300a4b3445c198605d7307de"
SUBMISSION48_SHA256 = "97e45c58c4a5137b04920aaa53e6db0f80ec70ba886aa5d68b871ddc7c8a44c8"

OFFICIAL_NAADAM = ROOT / "learn2design/example_algorithms/na_adam_gd.py"
PUBLIC_RECIPE = ROOT / "learn2design/scripts/uifo_na_adam_gd.py"
SUBMISSION48 = ROOT / ".weco/overnight_a100/submission_candidate_archive20_archive60/submission.py"

PUBLIC_INVOCATION = {
    "learning_rate": 0.1,
    "patience": None,
    "noise_std_start": 0.3,
    "noise_std_end": 0.0,
    "noise_schedule": "exponential",
    "noise_injection": "update",
    "noise_clip_norm": None,
    "noise_anneal_iters": 5000,
    "noise_anneal_budget_fraction": 0.5,
    "noise_cap_relative_to_update": 0.25,
    "noise_cap_start_iter": 500,
}

OFFICIAL_HARDWARE = {
    "gpu": "NVIDIA H100 SXM5 GPU",
    "gpu_memory_gib": 80,
    "cpu": "Intel Xeon Platinum 8468",
    "vcpus": 16,
    "ram_gib": 128,
    "disk_gib": 40,
    "os": "Ubuntu 22.04 LTS",
    "cuda": "13",
}

EXPECTED_EVALUATOR_FINGERPRINT = "96c2d637800937dd82cd91e18e55a60cabdafbd15f90fe66b9d556091dd82e68"
EXPECTED_EVALUATOR_PACKAGES = {
    "dfbench": {
        "version": "0.3.3",
        "normalized_record_sha256": "232e265d2f54c23e04994f29b240c2b8482ce1dd3021e79591cf00e21dd201a2",
        "metadata_sha256": "17f4a96496cdb00be0509024b01cfa7f594d41146eac327610ac055bde32cb0f",
    },
    "differometor": {
        "version": "0.0.5",
        "normalized_record_sha256": "e3ce9842b13a74772e6d79b2fea690eb0e36d2d8f31162a9ba789de1f99d13bc",
        "metadata_sha256": "f15c7a89818741f7c09c0c21c07546003cc337b4e5a0f008bba1cee3a1aa4126",
    },
}
EXPECTED_EVALUATOR_SOURCES = {
    "dfbench": "e23605e0339c556ad836bc9c286e4619c236cf0dceb5a3f6d003a4851f4ea258",
    "differometor": "ce6b54f02575d4e2d377f71cae02ff300c7754ce0fce753168c5bdafed5d4ec3",
}


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_local_authorities() -> dict[str, object]:
    """Fail before Objective construction if any public or submitted byte drifts."""
    observed = {
        "official_naadam_sha256": _sha256(OFFICIAL_NAADAM),
        "public_recipe_sha256": _sha256(PUBLIC_RECIPE),
        "submission48_sha256": _sha256(SUBMISSION48),
    }
    expected = {
        "official_naadam_sha256": OFFICIAL_NAADAM_SHA256,
        "public_recipe_sha256": PUBLIC_RECIPE_SHA256,
        "submission48_sha256": SUBMISSION48_SHA256,
    }
    if observed != expected:
        raise RuntimeError(f"EXP-076 authority byte drift: expected={expected} observed={observed}")
    return {
        "objective_evaluations": 0,
        "upstream_head": UPSTREAM_HEAD,
        **observed,
        "official_naadam_commit": OFFICIAL_NAADAM_COMMIT,
        "official_naadam_blob": OFFICIAL_NAADAM_BLOB,
        "invocation": dict(PUBLIC_INVOCATION),
        "official_hardware": dict(OFFICIAL_HARDWARE),
        "organizer_0590_invocation_proven": False,
        "claim": "source_pinned_public_recipe_h100_gpu_matched_screen",
    }
