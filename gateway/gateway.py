"""The door itself."""
import time

from .breaker import Breaker
from .errors import Bad, Down, Trouble
from .retry import Retry


class NoModel(Trouble):
    """Every model failed."""


class Gateway:
    def __init__(self, models, retry=None, breaker=Breaker, clock=time.perf_counter, route=None, cache=None):
        self.cache = cache
        self.route = route or (lambda models, a: models)
        if not models:
            raise ValueError("give me at least one model")
        self.models, self.retry, self.clock = list(models), retry or Retry(), clock
        self.breakers = {m.name: breaker() for m in self.models}

    def order(self, a):
        return self.route(self.models, a)

    def __call__(self, a):
        if self.cache and (r := self.cache.get(a)):
            return r
        tried = []
        for m in self.order(a):
            b = self.breakers[m.name]
            if not b.allow():
                tried.append((m.name, "has a pause"))
                continue
            start = self.clock()
            try:
                r = self.retry(m, a)
            except Bad:
                b.good()                 # the model is fine, the question is not
                raise
            except Trouble as e:
                b.failed()
                tried.append((m.name, str(e)))
                continue
            b.good()
            r.seconds, r.tried = self.clock() - start, tried
            if self.cache:
                self.cache.put(a, r)
            return r
        raise NoModel("; ".join(f"{n}: {why}" for n, why in tried))
