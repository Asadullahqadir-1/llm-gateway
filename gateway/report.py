"""What happened today?"""


def part(values, p):
    """The value that p of all values stay below."""
    v = sorted(values)
    return v[min(len(v) - 1, int(len(v) * p))] if v else 0.


def report(log, since=0.):
    out = {}
    for (model,) in log.rows("select distinct model from call where ok = 1 and cached = 0 and at >= ?", since):
        rows = log.rows("select seconds, cost, tokens_in + tokens_out from call where model = ? and ok = 1 and cached = 0 and at >= ?", model, since)
        s = [r[0] for r in rows]
        out[model] = {"calls": len(rows), "p50": part(s, .5), "p95": part(s, .95), "cost": sum(r[1] for r in rows), "tokens": sum(r[2] for r in rows)}
    all_, bad, cached = log.rows("select count(*), coalesce(sum(1 - ok), 0), coalesce(sum(cached), 0) from call where at >= ?", since)[0]
    return {"models": out, "calls": all_, "failed": bad, "from cache": cached, "cost": sum(m["cost"] for m in out.values())}


def table(r):
    lines = [f"{'model':16}{'calls':>7}{'p50 s':>8}{'p95 s':>8}{'tokens':>9}{'cost':>10}"]
    lines += [f"{n:16}{m['calls']:>7}{m['p50']:>8.2f}{m['p95']:>8.2f}{m['tokens']:>9}{m['cost']:>10.4f}" for n, m in sorted(r["models"].items())]
    return "\n".join(lines + [f"{r['calls']} questions, {r['failed']} failed, {r['from cache']} from the cache, cost {r['cost']:.4f}"])
