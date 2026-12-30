import pytest

from gateway.errors import Bad, Busy
from gateway.models import Pretend
from gateway.retry import Retry
from gateway.types import ask


def go(says, **more):
    waits = []
    m = Pretend(says=says)
    return m, waits, lambda: Retry(sleep=waits.append, chance=lambda: 1., **more)(m, ask("q"))


def test_waits_longer_each_time():
    m, waits, run = go([Busy(), Busy(), "ok"])
    assert run().text == "ok" and waits == [.5, 1.]


def test_the_model_knows_better():
    m, waits, run = go([Busy(wait=3), "ok"])
    run()
    assert waits == [3]


def test_gives_up():
    m, waits, run = go([Busy()] * 5)
    with pytest.raises(Busy):
        run()
    assert len(m.asked) == 3


def test_a_wait_that_is_too_long_is_not_waited():
    m, waits, run = go([Busy(wait=600), "ok"])
    with pytest.raises(Busy):
        run()
    assert waits == []


def test_a_wrong_question_is_not_repeated():
    m, waits, run = go([Bad("x"), "ok"])
    with pytest.raises(Bad):
        run()
    assert len(m.asked) == 1
