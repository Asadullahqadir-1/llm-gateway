"""A small table of all questions. The texts themselves are not kept."""
import sqlite3
import threading
import time


class Log:
    def __init__(self, path=":memory:", clock=time.time):
        self.db, self.clock, self.lock = sqlite3.connect(path, check_same_thread=False), clock, threading.Lock()
        self.db.execute("create table if not exists call(at real, user text, model text, ok int, cached int, tokens_in int, tokens_out int, seconds real, cost real, why text)")

    def add(self, a, r=None, why=""):
        row = (self.clock(), a.user, r.model if r else "", int(r is not None), int(r.cached) if r else 0, r.tokens_in if r else 0, r.tokens_out if r else 0, r.seconds if r else 0., r.cost if r else 0., why)
        with self.lock:
            self.db.execute("insert into call values(?,?,?,?,?,?,?,?,?,?)", row)
            self.db.commit()

    def rows(self, sql, *args):
        with self.lock:
            return self.db.execute(sql, args).fetchall()
