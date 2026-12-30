from gateway.cache import Cache
from gateway.types import Reply, ask


def test_keep_and_forget(tmp_path):
    now = [100.]
    c = Cache(tmp_path / "c.db", keep=10, clock=lambda: now[0])
    c.put(ask("a"), Reply("1", "m", cost=5))
    r = c.get(ask("a", user="somebody else"))
    assert r.text == "1" and r.cached and r.cost == 0 and c.get(ask("b")) is None and (c.hits, c.misses) == (1, 1)
    assert Cache(tmp_path / "c.db", keep=10, clock=lambda: now[0]).get(ask("a")).text == "1"
    now[0] = 111
    assert c.get(ask("a")) is None


def test_not_for_chance_and_not_for_nothing():
    c = Cache()
    c.put(ask("a", temperature=1), Reply("1"))
    c.put(ask("b"), Reply("  "))
    assert c.get(ask("a", temperature=1)) is None and c.get(ask("b")) is None


def test_the_oldest_go_first():
    now = iter(range(1, 100))
    c = Cache(most=2, clock=lambda: next(now))
    for q in "abc":
        c.put(ask(q), Reply(q))
    assert c.get(ask("a")) is None and c.get(ask("c")).text == "c"
