"""Build L from exact retained MAL4-old bytes, preserving every original asset."""
from pathlib import Path
import hashlib
import inspect
import json
import zipfile

from .relock import phase_relock

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "run_data/structgen-20261008/mal4-v3c4/package"
EXPECTED = "5377ee6f02a45cec3abe64caad0cbc77125619e43bf42625d8722f5e6fdfdc22"
OLD_LIBRARY = "23dc809717e1d1e475b4818de46ca09104e6eaddefeee7ebcf2094e5085c24f7"
ANCHOR = "        n_near = len(Z) - B\n"
START = "        t0, clock0 = time.perf_counter(), float(obj.time_elapsed)\n"
PREPARE = '''        relocked = phase_relock(self, obj, ws, to_unbounded, _public_context(obj),
                                json.loads((_HERE / "endpoint_library.json").read_text())["entries"])
        t0, clock0 = time.perf_counter(), float(obj.time_elapsed)
'''
HOOK = '''        n_near = len(Z) - B
        self.relock_trace["admitted_pool_indices"] = list(range(len(Z), len(Z) + len(relocked)))
        if len(relocked):
            Z = np.concatenate([Z, relocked])
'''


def sha(data):
    return hashlib.sha256(data).hexdigest()


def source_text(original):
    if (sha(original.encode()) != EXPECTED or original.count(ANCHOR) != 1
            or original.count(START) != 1):
        raise ValueError("phase relock requires exact frozen MAL4-old source")
    helper = inspect.getsource(phase_relock)
    source = original.replace(START, PREPARE).replace(ANCHOR, HOOK)
    return source.replace("def _public_context(obj):", helper + "\n\ndef _public_context(obj):")


def build(out=None):
    out = Path(out) if out else ROOT / "run_data/day-review-20261010/novel/L"
    manifest = json.loads((BASE.parent / "build-manifest-MAL4.json").read_text())
    members = {}
    for name, expected in manifest["members"].items():
        data = (BASE / name).read_bytes()
        if sha(data) != expected:
            raise ValueError(f"frozen MAL4-old member differs: {name}")
        members[name] = data
    if sha(members["assets/endpoint_library.json"]) != OLD_LIBRARY:
        raise ValueError("phase relock old library identity differs")
    members["submission.py"] = source_text(members["submission.py"].decode()).encode()
    out.mkdir(parents=True, exist_ok=True)
    package = out / "package"
    for name, data in members.items():
        target = package / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    archive = out / "package.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as handle:
        for name, data in members.items():
            info = zipfile.ZipInfo(name, date_time=(2026, 10, 10, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            handle.writestr(info, data)
    record = dict(policy="L", mechanism="bounded phase alignment before initial audition",
                  parent_source_sha256=EXPECTED, parent_library_sha256=OLD_LIBRARY,
                  members={k: sha(v) for k, v in members.items()},
                  zip=str(archive), zip_sha256=sha(archive.read_bytes()),
                  scored_budget_seconds=14400, relock_call_cap_seconds=300,
                  qualification="unqualified; actual Objective runtime not tested locally")
    (out / "manifest.json").write_text(json.dumps(record, indent=2) + "\n")
    return record


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
