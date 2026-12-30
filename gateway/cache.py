"""Answers that we already have."""
import json
import sqlite3
import threading
import time
from dataclasses import asdict

from .types import Reply


class Cache:
    def __init__(self, path=":memory:", keep=86400, most=10_000, clock=time.time):
        self.db, self.keep, self.most, self.clock, self.lock = sqlite3.connect(path, check_same_thread=False), keep, most, clock, threading.Lock()
        self.db.execute("create table if not exists answer(key text primary key, body text, at real)")
        self.hits = self.misses = 0

    def get(self, a):
        """Only for temperature 0. With chance in it, the app wants a new answer every time."""
        if a.temperature > 0:
            return None
        with self.lock:
            row = self.db.execute("select body from answer where key = ? and at > ?", (a.key, self.clock() - self.keep)).fetchone()
            self.hits += bool(row)
            self.misses += not row
        if row:
            r = Reply(**json.loads(row[0]))
            r.cached, r.cost, r.seconds, r.tried = True, 0., 0., []
            return r

    def put(self, a, r):
        if a.temperature > 0 or not r.text.strip():
            return
        with self.lock:
            self.db.execute("insert or replace into answer values(?, ?, ?)", (a.key, json.dumps(asdict(r)), self.clock()))
            self.db.execute("delete from answer where key in (select key from answer order by at desc limit -1 offset ?)", (self.most,))
            self.db.commit()
