"""Equal questions that come at the same time share one answer."""
import threading


class Once:
    def __init__(self):
        self.lock, self.running = threading.Lock(), {}

    def __call__(self, key, work):
        with self.lock:
            job = self.running.get(key)
            first = job is None
            if first:
                job = self.running[key] = {"done": threading.Event(), "waiting": 0}
            else:
                job["waiting"] += 1
        if not first:
            job["done"].wait()
            if "bad" in job:
                raise job["bad"]
            return job["ok"]
        try:
            job["ok"] = work()
            return job["ok"]
        except BaseException as e:
            job["bad"] = e
            raise
        finally:
            with self.lock:
                del self.running[key]
            job["done"].set()
