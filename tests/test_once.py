import threading
import time
from concurrent.futures import ThreadPoolExecutor

import pytest

from gateway.once import Once


def test_one_call_for_many():
    once, calls, go = Once(), [], threading.Event()

    def work():
        calls.append(1)
        go.wait(2)
        return "answer"
    with ThreadPoolExecutor(8) as pool:
        jobs = [pool.submit(once, "k", work) for _ in range(8)]
        while not once.running or once.running["k"]["waiting"] < 7:
            time.sleep(.001)
        go.set()
        assert [j.result() for j in jobs] == ["answer"] * 8
    assert len(calls) == 1 and once.running == {}


def test_an_error_does_not_stay():
    once = Once()
    with pytest.raises(ValueError):
        once("k", lambda: int("x"))
    assert once("k", lambda: 5) == 5
