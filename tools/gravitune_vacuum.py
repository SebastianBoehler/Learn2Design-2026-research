"""Physical vacuum at unused directional-beamsplitter (circulator) ports, with a shared linking registry.

differometor 0.0.5 injects vacuum noise at unused mirror/beamsplitter ports but not at unused
directional_beamsplitter ports (docs/research/2026-10-19-pruning-study.md). fused2/vacfix.py patches
that by exec'ing a copy of differometor.build, but the copy gets its own empty LINKING_FUNCTIONS list
while differometor.simulate indexes the original list (imported by reference). Linked-parameter
indices from the patched build then point at whatever earlier builds left in the original list, so
results depend on process history (or fail: "Empty branch sequence"). Here the copy shares the original
list, so the patched build registers exactly like the stock one.
"""

import inspect
import sys
import types

import differometor.build  # noqa: F401
import differometor.simulate  # noqa: F401

_b = sys.modules["differometor.build"]
_s = sys.modules["differometor.simulate"]  # the package re-exports a *function* named simulate
_ORIG = _b.build
_OLD = 'if data["component"] in ["beamsplitter"]:'
_NEW = 'if data["component"] in ["beamsplitter", "directional_beamsplitter"]:'
_PATCHED = None


def _patched():
    src = inspect.getsource(_b)
    assert src.count(_OLD) == 1
    mod = types.ModuleType("differometor_build_vacuum")
    exec(compile(src.replace(_OLD, _NEW), "differometor_build_vacuum", "exec"), mod.__dict__)
    mod.LINKING_FUNCTIONS = _b.LINKING_FUNCTIONS  # the registry simulate() indexes
    assert _s.LINKING_FUNCTIONS is _b.LINKING_FUNCTIONS
    return mod.build


def enable():
    global _PATCHED
    _PATCHED = _PATCHED or _patched()
    _s.build = _PATCHED


def disable():
    _s.build = _ORIG
