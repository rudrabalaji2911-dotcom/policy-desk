"""Thread-safe token-bucket rate limiter with bounded memory."""

import math
import threading
import time
from collections.abc import Callable


class RateLimiter:
    """Allow up to per_minute requests per key, refilling continuously."""

    def __init__(self, per_minute: int, clock: Callable[[], float] = time.monotonic):
        self.capacity = float(per_minute)
        self.refill_per_second = per_minute / 60.0
        self.clock = clock
        self._buckets: dict[str, tuple[float, float]] = {}
        self._lock = threading.Lock()

    def check(self, key: str) -> int:
        """Return 0 when allowed, or whole seconds to wait before retrying."""
        with self._lock:
            now = self.clock()
            if len(self._buckets) > 10_000:
                # Prune idle buckets so an unbounded number of keys cannot exhaust memory.
                self._buckets = {k: v for k, v in self._buckets.items() if now - v[1] < 60}
            tokens, last = self._buckets.get(key, (self.capacity, now))
            tokens = min(self.capacity, tokens + (now - last) * self.refill_per_second)
            if tokens >= 1:
                self._buckets[key] = (tokens - 1, now)
                return 0
            self._buckets[key] = (tokens, now)
            return math.ceil((1 - tokens) / self.refill_per_second)
