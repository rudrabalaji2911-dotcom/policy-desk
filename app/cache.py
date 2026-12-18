"""Thread-safe TTL + LRU cache and deterministic cache-key hashing."""

import hashlib
import json
import threading
import time
from collections import OrderedDict
from collections.abc import Callable
from typing import Any


def cache_key(*parts: object) -> str:
    """Hash arbitrary JSON-serializable parts into a fixed-length key."""
    return hashlib.sha256(json.dumps(parts, sort_keys=True).encode()).hexdigest()


class TTLCache:
    """In-process thread-safe LRU cache with per-entry TTL expiration."""

    def __init__(
        self,
        ttl_seconds: float,
        max_items: int = 1000,
        clock: Callable[[], float] = time.monotonic,
    ):
        self.ttl = ttl_seconds
        self.max_items = max_items
        self.clock = clock
        self._items: OrderedDict[str, tuple[float, Any]] = OrderedDict()
        self._lock = threading.Lock()

    def get(self, key: str) -> Any | None:
        """Return cached value if present and unexpired, else None."""
        with self._lock:
            item = self._items.get(key)
            if item is None or item[0] <= self.clock():
                self._items.pop(key, None)
                return None
            self._items.move_to_end(key)
            return item[1]

    def put(self, key: str, value: Any) -> None:
        """Store value with TTL and evict the least-recently-used entry if full."""
        with self._lock:
            self._items[key] = (self.clock() + self.ttl, value)
            self._items.move_to_end(key)
            while len(self._items) > self.max_items:
                self._items.popitem(last=False)

    def clear(self) -> None:
        """Remove all cached entries."""
        with self._lock:
            self._items.clear()
