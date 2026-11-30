"""Give freed heap back to the operating system between pipeline stages.

Every stage parses the dataset, builds its own frame and throws it away. Python
frees those objects, but the C allocator keeps the arena they came from, so the
process's resident memory is the high-water mark of every stage that has run,
not the cost of the one that is running. On a 512 MB instance a ten-stage run
therefore crept up to the ceiling and was killed by the platform while the
forecast stage was loading its frame: the run stopped at seven of ten stages and
the UI showed a run that would never progress again.

Calling :func:`release_memory` after each stage keeps residency at "this stage"
instead of "all stages so far". It is deliberately cheap and never raises — a
stage must not fail because housekeeping did.
"""

from __future__ import annotations

import gc
import sys


def release_memory() -> None:
    """Collect garbage, then ask glibc to return unused arenas to the OS."""
    try:
        gc.collect()
    except Exception:
        return
    if not sys.platform.startswith("linux"):
        return
    try:
        import ctypes

        libc = ctypes.CDLL("libc.so.6")
        # glibc only trims on the main arena by default; 0 asks for every arena,
        # which is what a multi-threaded process (uvicorn, BLAS, joblib) has.
        libc.malloc_trim(0)
    except Exception:
        # musl, a missing symbol, or a non-glibc image: the gc pass above is
        # still worth having, so this is not an error.
        pass
