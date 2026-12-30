import pytest

from gateway.limits import Rate, TooMuch


def test_rate():
    now = [0.]
    r = Rate(per_minute=60, burst=2, clock=lambda: now[0])
    r.take("a"), r.take("a"), r.take("b")
    with pytest.raises(TooMuch) as e:
        r.take("a")
    assert e.value.wait == 1
    now[0] = 1.
    r.take("a")
    now[0] = 500.
    r.take("a"), r.take("a")
    with pytest.raises(TooMuch):
        r.take("a")
