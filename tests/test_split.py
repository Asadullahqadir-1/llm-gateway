from gateway.models import Pretend
from gateway.split import place, split
from gateway.types import ask

MODELS = [Pretend("old"), Pretend("new")]


def first(user, share):
    return split("test1", "new", share)(MODELS, ask("x", user=user))[0].name


def test_share():
    got = [first(f"user{i}", .2) for i in range(5000)]
    assert .17 < got.count("new") / 5000 < .23
    assert [first(f"user{i}", .2) for i in range(50)] == got[:50]


def test_who_has_it_keeps_it_when_the_share_grows():
    assert all(first(f"u{i}", .5) == "new" for i in range(300) if first(f"u{i}", .1) == "new") and place("a", "x") != place("a", "y")
