"""The door itself."""
import time

from .breaker import Breaker
from .errors import Bad, Down, Trouble
from .models import guess
from .once import Once
from .retry import Retry


class NoModel(Trouble):
    """Every model failed."""


class Gateway:
    def __init__(self, models, retry=None, breaker=Breaker, clock=time.perf_counter, route=None, cache=None, rate=None, budget=None, log=None):
        self.log = log
        self.cache, self.rate, self.budget, self.once = cache, rate, budget, Once()
        self.route = route or (lambda models, a: models)
        if not models:
            raise ValueError("give me at least one model")
        self.models, self.retry, self.clock = list(models), retry or Retry(), clock
        self.breakers = {m.name: breaker() for m in self.models}

    def order(self, a):
        return self.route(self.models, a)

    def __call__(self, a):
        try:
            r = self.take(a)
        except Trouble as e:
            if self.log:
                self.log.add(a, why=f"{type(e).__name__}: {e}"[:200])
            raise
        if self.log:
            self.log.add(a, r)
        return r

    def take(self, a):
        if self.rate:
            self.rate.take(a.user)
        if self.cache and (r := self.cache.get(a)):
            return r
        held = self.budget.hold(a.user, max((m.cost(guess(a.text), a.max_tokens) for m in self.models), default=0.)) if self.budget else None
        r = None
        try:
            r = self.once(a.key, lambda: self.answer(a)) if a.temperature == 0 else self.answer(a)
            return r
        finally:
            if held:
                self.budget.settle(held, r.cost if r else 0.)

    def answer(self, a):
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
