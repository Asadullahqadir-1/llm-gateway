"""A gateway from a JSON file. Keys are named there, their values come from the environment."""
import json
import os
from pathlib import Path

from .cache import Cache
from .gateway import Gateway
from .limits import Budget, Rate
from .log import Log
from .models import ChatServer, Ollama, Pretend
from .private import private
from .route import by_quality

KINDS = {"ollama": Ollama, "chat": ChatServer, "pretend": Pretend}


def build(settings, env=os.environ):
    models = []
    for i, m in enumerate(settings.get("models", []), 1):
        m = dict(m)
        kind, hide = m.pop("kind", None), m.pop("private", False)
        if kind not in KINDS:
            raise ValueError(f"model {i}: kind must be one of {', '.join(KINDS)}, not {kind!r}")
        if "key" in m:
            raise ValueError(f"model {i}: never write a key into this file. Use key_from with the name of an environment variable")
        if name := m.pop("key_from", None):
            if not env.get(name):
                raise ValueError(f"model {i}: the environment variable {name} is not set")
            m["key"] = lambda name=name: env[name]
        try:
            model = KINDS[kind](**m)
        except TypeError as e:
            raise ValueError(f"model {i}: {e}") from None
        models.append(private(model) if hide else model)
    c, r, b = settings.get("cache"), settings.get("rate"), settings.get("budget")
    return Gateway(models, route=by_quality if settings.get("route") == "quality" else None, cache=Cache(**c) if c is not None else None,
                   rate=Rate(**r) if r else None, budget=Budget(**b) if b else None, log=Log(settings.get("log", ":memory:")))


def load(path, env=os.environ):
    return build(json.loads(Path(path).read_text(encoding="utf-8")), env)
