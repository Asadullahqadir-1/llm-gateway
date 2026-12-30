import pytest

from gateway.errors import Bad, Down
from gateway.gateway import Gateway, NoModel
from gateway.models import Pretend
from gateway.retry import Retry
from gateway.types import ask

quick = Retry(sleep=lambda s: None)


def test_the_next_one_takes_over():
    r = Gateway([Pretend("a", [Down("off")]), Pretend("b")], quick)(ask("hi"))
    assert r.model == "b" and r.tried == [("a", "off")]


def test_nobody_answers():
    with pytest.raises(NoModel, match="a: off; b: gone"):
        Gateway([Pretend("a", [Down("off")]), Pretend("b", [Down("gone")])], quick)(ask("hi"))


def test_a_wrong_question_stops_at_once():
    b = Pretend("b")
    with pytest.raises(Bad):
        Gateway([Pretend("a", [Bad("too long")]), b], quick)(ask("hi"))
    assert b.asked == []


def test_a_broken_model_is_skipped():
    a = Pretend("a", [Down("x")] * 9)
    g = Gateway([a, Pretend("b")], quick)
    for _ in range(5):
        g(ask("hi"))
    assert len(a.asked) == 3 and g(ask("hi")).tried == [("a", "has a pause")]


def test_cache():
    from gateway.cache import Cache
    m = Pretend("a", price_out=9.)
    g = Gateway([m], cache=Cache())
    assert g(ask("hi")).cost > 0 and g(ask("hi")).cost == 0 and len(m.asked) == 1
