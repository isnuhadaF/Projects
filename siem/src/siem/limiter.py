import time
from collections.abc import Callable
from collections import defaultdict

class LoginLimiter:
    def __init__(self, max_failures: int, window_seconds: float, clock: Callable[[], float] = time.monotonic,) -> None:
        self._failures: dict[str, list[float]] = defaultdict(list)
        self._max_failures = max_failures
        self._window = window_seconds
        self._clock = clock

    def _recent(self, address: str) -> list[float]:
        now = self._clock()
        kept = [t for t in self._failures[address] if now - t < self._window]
        if kept:
            self._failures[address] = kept
        else:
            self._failures.pop(address, None)
        return kept

    def record_failure(self, address: str) -> None:
        self._recent(address)
        self._failures[address].append(self._clock())

    def is_blocked(self, address: str) -> bool:
        return len(self._recent(address)) >= self._max_failures

    def reset(self, address: str) -> None:
        self._failures.pop(address, None)