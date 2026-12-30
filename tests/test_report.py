from gateway.log import Log
from gateway.report import part, report, table
from gateway.types import Reply, ask


def test_report():
    log = Log(clock=lambda: 50)
    for s in (1., 2., 9.):
        log.add(ask("x"), Reply("a", "m", 10, 5, s, .5))
    log.add(ask("x"), Reply("a", "m", cached=True))
    log.add(ask("x"), why="Down")
    r = report(log)
    assert r["models"]["m"] == {"calls": 3, "p50": 2., "p95": 9., "cost": 1.5, "tokens": 45}
    assert (r["calls"], r["failed"], r["from cache"]) == (5, 1, 1) and "5 questions, 1 failed" in table(r)
    assert report(log, since=99)["calls"] == 0


def test_part():
    assert part([], .5) == 0 and part([3], .99) == 3
