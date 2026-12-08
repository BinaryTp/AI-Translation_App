"""Rate limiting, to protect free-tier quotas from being used up."""

import threading
import time
from collections import deque


class RateLimiter:
    """Allows a call only if every window has room.

    limits is a list of (max_calls, period_seconds) pairs, e.g.
    [(5, 60), (100, 86_400)] means at most 5 calls a minute and 100 a day.
    Thread-safe, so one limiter can be shared by all users of the server.
    """

    def __init__(self, limits, clock=time.monotonic):
        self._limits = list(limits)
        self._clock = clock
        self._longest = max(period for _, period in self._limits)
        self._calls = deque()
        self._lock = threading.Lock()

    def _forget_old(self, now):
        while self._calls and now - self._calls[0] >= self._longest:
            self._calls.popleft()

    def _calls_within(self, now, period):
        return sum(1 for t in self._calls if now - t < period)

    def try_acquire(self):
        """Record a call and return True if it is within every limit,
        otherwise record nothing and return False."""
        with self._lock:
            now = self._clock()
            self._forget_old(now)
            if any(
                self._calls_within(now, period) >= max_calls
                for max_calls, period in self._limits
            ):
                return False
            self._calls.append(now)
            return True

    def retry_after(self):
        """Seconds until a call would be allowed again (0 if allowed now)."""
        with self._lock:
            now = self._clock()
            self._forget_old(now)
            wait = 0.0
            for max_calls, period in self._limits:
                recent = [t for t in self._calls if now - t < period]
                if len(recent) >= max_calls:
                    # The oldest call that still counts must leave the window.
                    oldest_counted = recent[len(recent) - max_calls]
                    wait = max(wait, period - (now - oldest_counted))
            return wait
