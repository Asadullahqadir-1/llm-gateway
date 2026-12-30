"""When the first model takes longer than usual, ask the second one too. The faster answer wins."""
import queue
import threading

from .errors import Trouble


def hedge(models, a, after=2.):
    """The slower answer is thrown away. It still costs, so use this only where waiting is worse than paying."""
    got = queue.Queue()

    def work(m):
        try:
            got.put((m.name, m(a), None))
        except Trouble as e:
            got.put((m.name, None, e))
    left, open_, last = list(models), 0, None
    while left or open_:
        if left:
            threading.Thread(target=work, args=(left.pop(0),), daemon=True).start()
            open_ += 1
        try:
            _, r, e = got.get(timeout=after if left else None)
        except queue.Empty:
            continue
        open_ -= 1
        if r:
            return r
        last = e
    raise last
