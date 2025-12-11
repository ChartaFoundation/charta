"""Rate limiting for crawlers."""

import time
from typing import Optional


class RateLimiter:
    """Simple rate limiter using token bucket algorithm."""

    def __init__(self, rate: float = 2.0):
        """
        Initialize rate limiter.

        Args:
            rate: Maximum requests per second
        """
        self.rate = rate
        self.min_interval = 1.0 / rate if rate > 0 else 0
        self.last_request_time: Optional[float] = None

    def wait(self) -> None:
        """Wait if necessary to respect rate limit."""
        if self.min_interval == 0:
            return

        now = time.time()
        if self.last_request_time is not None:
            elapsed = now - self.last_request_time
            if elapsed < self.min_interval:
                sleep_time = self.min_interval - elapsed
                time.sleep(sleep_time)

        self.last_request_time = time.time()
