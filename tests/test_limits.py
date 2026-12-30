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


def test_budget():
    from gateway.limits import Budget
    today = ["1"]
    b = Budget(1., day=lambda: today[0], special={"boss": 5.})
    b.settle(b.hold("a", .8), .3)
    assert b.left("a") == pytest.approx(.7)
    b.hold("a", .7)
    with pytest.raises(TooMuch, match="0.0000 left"):
        b.hold("a", .1)
    b.hold("boss", 4.)
    today[0] = "2"
    b.hold("a", 1.)
