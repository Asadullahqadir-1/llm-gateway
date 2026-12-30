"""Wait longer after every try, with a little chance in it, so that a thousand apps do not come back together."""
import random
import time

from .errors import Busy


class Retry:
    def __init__(self, times=3, first=.5, most=20., sleep=time.sleep, chance=random.random):
        self.times, self.first, self.most, self.sleep, self.chance = times, first, most, sleep, chance

    def wait(self, n, e):
        if e.wait is not None:
            return min(self.most, e.wait)
        return min(self.most, self.first * 2 ** n) * (.5 + .5 * self.chance())

    def __call__(self, model, a):
        for n in range(self.times):
            try:
                return model(a)
            except Busy as e:
                if n == self.times - 1 or (e.wait or 0) > self.most:
                    raise
                self.sleep(self.wait(n, e))
