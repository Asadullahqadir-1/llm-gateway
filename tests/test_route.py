from gateway.gateway import Gateway
from gateway.models import Pretend
from gateway.route import by_quality, hardness
from gateway.types import ask

SMALL, BIG = Pretend("small", quality=1, room=2000), Pretend("big", quality=3, price_out=5., room=100_000)


def names(a):
    return [m.name for m in by_quality([BIG, SMALL], a)]


def test_easy_and_hard():
    assert names(ask("What is the capital of Pakistan?")) == ["small", "big"]
    assert names(ask("Compare both designs step by step:\n```\nx = 1;\n```")) == ["big", "small"]
    assert hardness(ask("hi")) < .1


def test_what_does_not_fit_is_left_out():
    assert names(ask("x" * 40_000)) == ["big"]


def test_the_app_can_decide():
    assert names(ask("hi", tags={"quality": 3}))[0] == "big"


def test_in_the_gateway():
    assert Gateway([BIG, SMALL], route=by_quality)(ask("hi")).model == "small"
