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


class Budget:
    """Money per user and day. The most it can cost is set aside before the question, the rest is given back after it."""

    def __init__(self, per_day=1., day=lambda: time.strftime("%Y-%m-%d"), special=None):
        self.per_day, self.day, self.special, self.lock, self.spent = per_day, day, special or {}, threading.Lock(), {}

    def left(self, user):
        return self.special.get(user, self.per_day) - self.spent.get((user, self.day()), 0.)

    def hold(self, user, most):
        with self.lock:
            if most > self.left(user) + 1e-12:
                raise TooMuch(f"{user} has only {max(0., self.left(user)):.4f} left for today")
            key = (user, self.day())
            self.spent = {k: v for k, v in self.spent.items() if k[1] == key[1]}
            self.spent[key] = self.spent.get(key, 0.) + most
            return key, most

    def settle(self, held, real):
        key, most = held
        with self.lock:
            if key in self.spent:
                self.spent[key] += real - most
