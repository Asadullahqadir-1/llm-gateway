"""Compare two models with real questions. The same user always gets the same one."""
import hashlib


def place(user, name):
    """A number from 0 to 1 that never changes for this user and this test."""
    return int(hashlib.sha256(f"{name}:{user}".encode()).hexdigest()[:8], 16) / 2 ** 32


def split(name, new, share):
    """A route: this share of the users gets the new model first."""
    def route(models, a):
        first = [m for m in models if m.name == new]
        rest = [m for m in models if m.name != new]
        return first + rest if place(a.user, name) < share else rest + first
    return route
