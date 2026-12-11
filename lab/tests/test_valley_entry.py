"""Cluster entry of the VALLEY-inspired runner: library replacement and engine-path override."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("valley_entry", ROOT / "lab/valley/cluster_entry.py")
entry = importlib.util.module_from_spec(spec)
spec.loader.exec_module(entry)


def test_job_library_is_replaced_by_the_valley_library():
    argv = ["--topology-seed", "3", "--library", "assets/lib-v5.json", "--budget", "60", "--core", "difo"]
    out = entry.rewrite(argv, Path("/r/libs/lib-v6.json"))
    assert out == ["--topology-seed", "3", "--budget", "60", "--core", "difo", "--library", "/r/libs/lib-v6.json"]


def test_inline_library_form_is_replaced_too():
    out = entry.rewrite(["--library=x.json", "--step", "adam"], Path("lib.json"))
    assert out == ["--step", "adam", "--library", "lib.json"]


def test_source_labels_outside_the_repo_are_absolute(tmp_path):
    from lab.valley.runner import label

    inside = ROOT / "lab/valley/step.py"
    assert label(inside, ROOT) == "lab/valley/step.py"
    outside = tmp_path / "symmetry.py"
    outside.write_text("")
    assert label(outside, ROOT) == str(outside.resolve())
