from gateway.breaker import Breaker


def test_breaker():
    now = [0.]
    b = Breaker(2, 10, clock=lambda: now[0])
    b.failed()
    assert b.allow() and b.state == "closed"
    b.failed()
    assert not b.allow() and b.state == "open"
    now[0] = 11
    assert b.state == "half open" and b.allow() and not b.allow()       # only one question tests it
    b.failed()
    assert not b.allow()
    now[0] = 22
    assert b.allow()
    b.good()
    assert b.state == "closed" and b.allow() and b.allow()
