import threading

import pytest

from gateway.errors import Down
from gateway.hedge import hedge
from gateway.models import Pretend
from gateway.types import ask


class Slow(Pretend):
    def __init__(self, name):
        super().__init__(name)
        self.go = threading.Event()

    def __call__(self, a):
        self.go.wait(5)
        return super().__call__(a)


def test_the_faster_one_wins():
    slow = Slow("slow")
    assert hedge([slow, Pretend("fast")], ask("x"), after=.02).model == "fast"
    slow.go.set()


def test_the_second_is_not_asked_without_need():
    b = Pretend("b")
    assert hedge([Pretend("a"), b], ask("x"), after=1).model == "a" and b.asked == []


def test_an_error_goes_on_at_once():
    assert hedge([Pretend("a", [Down("x")]), Pretend("b")], ask("x"), after=60).model == "b"
    with pytest.raises(Down, match="y"):
        hedge([Pretend("a", [Down("x")]), Pretend("b", [Down("y")])], ask("x"), after=60)
