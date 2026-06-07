from __future__ import annotations

from contextlib import contextmanager
from time import perf_counter
from typing import Iterator


class Timer:
    elapsed_ms: float

    def __init__(self) -> None:
        self.elapsed_ms = 0.0


@contextmanager
def measure_ms() -> Iterator[Timer]:
    timer = Timer()
    start = perf_counter()
    try:
        yield timer
    finally:
        timer.elapsed_ms = (perf_counter() - start) * 1000

