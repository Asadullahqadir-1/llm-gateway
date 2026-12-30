"""How fast and how much each user may ask."""
import threading
import time

from .errors import Trouble


class TooMuch(Trouble):
    def __init__(self, text, wait=0.):
        super().__init__(text)
        self.wait = wait


class Rate:
    """A bucket for every user. It fills slowly, every question takes one drop."""

    def __init__(self, per_minute=60, burst=10, clock=time.monotonic):
        self.speed, self.burst, self.clock, self.lock, self.buckets = per_minute / 60, burst, clock, threading.Lock(), {}

    def take(self, user, n=1):
        with self.lock:
            now = self.clock()
            level, at = self.buckets.get(user, (self.burst, now))
            level = min(self.burst, level + (now - at) * self.speed)
            if level < n:
                self.buckets[user] = (level, now)
                raise TooMuch(f"{user} asks too fast", round((n - level) / self.speed, 2))
            self.buckets[user] = (level - n, now)
            if len(self.buckets) > 10_000:
                self.buckets = {u: b for u, b in self.buckets.items() if (now - b[1]) * self.speed < self.burst}
