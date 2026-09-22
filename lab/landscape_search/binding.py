"""Restore process-local hooks when reusing the frozen architecture runner."""
from contextlib import contextmanager


@contextmanager
def hooks(bindings):
    previous = []
    try:
        for module, name, value in bindings:
            previous.append((module, name, getattr(module, name)))
            setattr(module, name, value)
        yield
    finally:
        for module, name, value in reversed(previous):
            setattr(module, name, value)

