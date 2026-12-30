"""python examples/storm.py
500 questions. The first model fails half of the time, the second one is slow to recover. How many people notice?"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from gateway.breaker import Breaker
from gateway.cache import Cache
from gateway.errors import Busy, Down
from gateway.gateway import Gateway, NoModel
from gateway.models import Pretend
from gateway.retry import Retry
from gateway.types import ask


class Shaky(Pretend):
    def __init__(self, name, luck, busy, down):
        super().__init__(name)
        self.luck, self.busy, self.down = luck, busy, down

    def __call__(self, a):
        x = self.luck.random()
        if x < self.busy:
            raise Busy()
        if x < self.busy + self.down:
            raise Down("broken")
        return super().__call__(a)


def storm(n=500, seed=1):
    luck, now = random.Random(seed), [0.]
    a, b = Shaky("first", luck, .3, .2), Shaky("second", luck, .1, .05)
    alone = sum(not _works(a, i) for i in range(n))
    tick = lambda: now[0]
    g = Gateway([a, b], Retry(sleep=lambda s: None, chance=luck.random), lambda: Breaker(3, 5, tick), cache=Cache())
    failed = 0
    for i in range(n):
        now[0] += .1
        try:
            g(ask(f"question {luck.randrange(n)}"))
        except NoModel:
            failed += 1
    return alone, failed, g.cache.hits


def _works(model, i):
    try:
        return model(ask(f"q{i}")) is not None
    except (Busy, Down):
        return False


if __name__ == "__main__":
    alone, failed, hits = storm()
    print(f"without the gateway: {alone} of 500 failed\nwith the gateway:    {failed} of 500 failed, {hits} came from the cache")
