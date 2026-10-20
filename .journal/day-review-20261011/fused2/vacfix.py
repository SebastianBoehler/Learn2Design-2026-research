"""Physical-vacuum patch for differometor.build: unused directional-beamsplitter ports get vacuum noise,
like unused mirror/beamsplitter ports already do. enable()/disable() swap differometor.simulate.build."""
import inspect, sys, types
import differometor.build  # noqa: F401
import differometor.simulate  # noqa: F401
_b = sys.modules['differometor.build']
_s = sys.modules['differometor.simulate']  # the package re-exports a *function* named simulate

_ORIG = _b.build
_OLD = 'if data["component"] in ["beamsplitter"]:'
_NEW = 'if data["component"] in ["beamsplitter", "directional_beamsplitter"]:'


def _patched():
    src = inspect.getsource(_b)
    assert src.count(_OLD) == 1
    mod = types.ModuleType("differometor_build_vacfix")
    exec(compile(src.replace(_OLD, _NEW), "differometor_build_vacfix", "exec"), mod.__dict__)
    # share the simulator's linking-function registry; a private copy made results depend on evaluation order
    mod.LINKING_FUNCTIONS = _b.LINKING_FUNCTIONS
    return mod.build


_PATCHED = None


def enable():
    global _PATCHED
    _PATCHED = _PATCHED or _patched()
    _s.build = _PATCHED


def disable():
    _s.build = _ORIG
