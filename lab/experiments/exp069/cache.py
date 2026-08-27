"""Persistent JAX compilation cache shared by EXP-069 stage processes."""

from __future__ import annotations

from pathlib import Path

import jax


def configure(path: Path) -> dict[str, object]:
    directory = path.resolve()
    directory.mkdir(parents=True, exist_ok=True)
    jax.config.update("jax_compilation_cache_dir", str(directory))
    jax.config.update("jax_persistent_cache_min_compile_time_secs", 0.0)
    return {
        "enabled": bool(jax.config.jax_enable_compilation_cache),
        "directory": str(directory),
        "minimum_compile_seconds": float(jax.config.jax_persistent_cache_min_compile_time_secs),
    }
