"""Retry temporary provider errors with jittered backoff and trip a circuit breaker."""

import random
import threading
import time
from collections.abc import Callable

from app.domain import ProviderError


def retry[T](
    work: Callable[[], T],
    attempts: int = 3,
    base_delay: float = 0.5,
    sleep: Callable[[float], None] = time.sleep,
) -> T:
    """Retry retryable ProviderErrors with exponential backoff and random jitter."""
    if attempts < 1:
        raise ValueError("attempts must be at least 1")
    for attempt in range(1, attempts + 1):
        try:
            return work()
        except ProviderError as error:
            if not error.retryable or attempt == attempts:
                raise
            delay = base_delay * (2 ** (attempt - 1)) * random.uniform(0.5, 1.5)
            sleep(delay)
    raise AssertionError("unreachable")


class CircuitBreaker:
    """Thread-safe circuit breaker: closed -> open -> half-open (single trial)."""

    def __init__(
        self,
        failure_threshold: int = 3,
        reset_seconds: float = 30,
        clock: Callable[[], float] = time.monotonic,
    ):
        self.failure_threshold = failure_threshold
        self.reset_seconds = reset_seconds
        self.clock = clock
        self.failures = 0
        self.opened_at: float | None = None
        self.trial_running = False
        self._lock = threading.Lock()

    @property
    def state(self) -> str:
        """Return 'closed', 'open', or 'half-open' based on elapsed reset time."""
        if self.opened_at is None:
            return "closed"
        if self.clock() - self.opened_at >= self.reset_seconds:
            return "half-open"
        return "open"

    def call[T](self, work: Callable[[], T]) -> T:
        """Run work when closed or as the single half-open trial; fail fast when open."""
        with self._lock:
            current = self.state
            if current == "open" or (current == "half-open" and self.trial_running):
                raise ProviderError("The AI service is resting after errors.", retryable=False)
            if current == "half-open":
                self.trial_running = True
        try:
            result = work()
        except ProviderError:
            with self._lock:
                self.failures += 1
                if self.trial_running or self.failures >= self.failure_threshold:
                    self.opened_at = self.clock()
                self.trial_running = False
            raise
        except BaseException:
            with self._lock:
                self.trial_running = False
            raise
        with self._lock:
            self.failures = 0
            self.opened_at = None
            self.trial_running = False
        return result
