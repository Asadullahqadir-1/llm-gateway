"""After several failures in a row a model gets a pause. Then one question may test it."""
import threading
import time


class Breaker:
    def __init__(self, failures=3, pause=30., clock=time.monotonic):
        self.failures, self.pause, self.clock, self.lock = failures, pause, clock, threading.Lock()
        self.bad, self.until, self.testing = 0, 0., False

    @property
    def state(self):
        return "closed" if self.bad < self.failures else "open" if self.clock() < self.until else "half open"

    def allow(self):
        with self.lock:
            s = self.state
            if s == "half open" and not self.testing:
                self.testing = True
                return True
            return s == "closed"

    def good(self):
        with self.lock:
            self.bad, self.testing = 0, False

    def failed(self):
        with self.lock:
            self.bad, self.testing = self.bad + 1, False
            if self.bad >= self.failures:
                self.until = self.clock() + self.pause
