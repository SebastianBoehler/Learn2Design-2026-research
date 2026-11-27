"""Persistent JAX compilation cache for HX3 evaluator runs, keyed by code and package identity.

JAX already keys each entry by HLO, compile options, jax/jaxlib version and device, so a stale hit is not a
correctness risk. We still put every code/package identity in a separate sub-directory, so that (a) a cache never
grows across source revisions, (b) "cold" is well defined (the key directory was empty) and (c) the result json
names exactly which cache a run used. Cached executables are bitwise those of a fresh compile.

The competition clock includes compile. Results record cache state and timings; a readout must never pool cached
and cold first-evaluation times (see `state` in `CacheStats.summary`).
"""
import hashlib
import json
import threading
from importlib import metadata
from pathlib import Path

PACKAGES = ("jax", "jaxlib", "jax-cuda12-plugin", "jax-cuda12-pjrt", "dfbench", "differometor", "numpy")


def _pkg_versions():
    out = {}
    for p in PACKAGES:
        try:
            out[p] = metadata.version(p)
        except metadata.PackageNotFoundError:
            out[p] = None
    return out


def tree_hash(paths):
    """sha256 over the sorted *.py files under each path (files or directories)."""
    h = hashlib.sha256()
    for root in paths:
        root = Path(root)
        files = [root] if root.is_file() else sorted(root.rglob("*.py"))
        for f in files:
            if "__pycache__" in f.parts:
                continue
            h.update(str(f.name).encode() + b"\0" + f.read_bytes() + b"\0")
    return h.hexdigest()


def cache_key(code_paths, device_kind="", extra=None):
    """(key, identity): key is a 16-hex digest of package versions, code tree hash, device kind and extra."""
    ident = dict(packages=_pkg_versions(), code=tree_hash(code_paths), device=device_kind, extra=extra or {})
    key = hashlib.sha256(json.dumps(ident, sort_keys=True).encode()).hexdigest()[:16]
    return key, ident


def count_entries(d):
    d = Path(d)
    return sum(1 for p in d.rglob("*") if p.is_file()) if d.exists() else 0


class CacheStats:
    """Counts JAX's compilation-cache events and compile durations in this process."""

    def __init__(self):
        self.events, self.durations, self.lock = {}, {}, threading.Lock()

    def on_event(self, name, *a, **k):
        if "compil" in name or "cache" in name:
            with self.lock:
                self.events[name] = self.events.get(name, 0) + 1

    def on_duration(self, name, secs, *a, **k):
        if "compil" in name or "cache" in name:
            with self.lock:
                n, s = self.durations.get(name, (0, 0.0))
                self.durations[name] = (n + 1, s + float(secs))

    def hits_misses(self):
        hits = sum(v for k, v in self.events.items() if k.endswith("cache_hits"))
        misses = sum(v for k, v in self.events.items() if k.endswith("cache_misses"))
        return hits, misses

    def summary(self):
        hits, misses = self.hits_misses()
        return dict(hits=hits, misses=misses, hit_rate=None if hits + misses == 0 else round(hits / (hits + misses), 4),
                    events=dict(self.events), durations={k: [n, round(s, 2)] for k, (n, s) in self.durations.items()})


def enable(root, code_paths, device_kind="", extra=None):
    """Turn on the persistent cache under root/<key>; returns a dict to store in the result json (updated by
    `finish`). root None or "" disables the cache and records state "off"."""
    import jax
    stats = CacheStats()
    try:
        jax.monitoring.register_event_listener(stats.on_event)
        jax.monitoring.register_event_duration_secs_listener(stats.on_duration)
    except AttributeError:  # older jax without the public monitoring API
        pass
    if not root:
        return dict(state="off", stats=stats)
    key, ident = cache_key(code_paths, device_kind, extra)
    d = Path(root) / key
    d.mkdir(parents=True, exist_ok=True)
    before = count_entries(d)
    try:  # XLA cache in d/xla plus the engine's reference-simulation and share-check memos in d (bitwise neutral)
        from differometor_fast import _cache as dc
        dc.enable_startup_caches(str(d))
        mode = "difo-startup"
    except ImportError:
        jax.config.update("jax_compilation_cache_dir", str(d / "xla"))
        jax.config.update("jax_persistent_cache_min_compile_time_secs", 0.0)
        jax.config.update("jax_persistent_cache_min_entry_size_bytes", 0)
        mode = "xla-only"
    # JAX's default also turns on XLA's per-fusion autotune cache *inside the cache directory*, and that path is
    # part of every key: a copied or re-mounted cache then never hits (Leonardo b-keyprobe2, Nov 27). Turn it off.
    jax.config.update("jax_persistent_cache_enable_xla_caches", "none")
    return dict(state="cold" if before == 0 else "warm", dir=str(d), key=key, identity=ident, mode=mode,
                entries_before=before, stats=stats)


def finish(info):
    """Serialisable record: drops the stats object, adds counts and entries written by this process."""
    out = {k: v for k, v in info.items() if k != "stats"}
    out.update(info["stats"].summary())
    if "dir" in info:
        out["entries_after"] = count_entries(info["dir"])
    return out
