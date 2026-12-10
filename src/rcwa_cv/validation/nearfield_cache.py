"""Temporary grcwa scattering cache for a single sequential field evaluation."""
from contextlib import contextmanager


@contextmanager
def scattering_cache():
    import grcwa.rcwa as native

    original = native.GetSMatrix
    blocks, identity = {}, None

    def cached(first, last, q, phi, kp, thickness):
        nonlocal identity
        current = (q, phi, kp, thickness)
        if identity is None or any(a is not b for a, b in zip(identity, current, strict=True)):
            blocks.clear()
            identity = current
        key = (first, last)
        if key not in blocks:
            blocks[key] = original(first, last, q, phi, kp, thickness)
        return blocks[key]

    native.GetSMatrix = cached
    try:
        yield
    finally:
        native.GetSMatrix = original
        blocks.clear()
