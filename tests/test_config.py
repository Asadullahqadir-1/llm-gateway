import pytest

from gateway.config import build
from gateway.types import ask


def test_build():
    g = build({"models": [{"kind": "pretend", "name": "a", "private": True}], "cache": {}, "rate": {"burst": 3}, "budget": {"per_day": 2}, "route": "quality"})
    assert g(ask("mail x@y.com")).text == "a: mail x@y.com" and g.cache and g.rate.burst == 3 and g.budget.per_day == 2


def test_keys_come_from_the_environment():
    m = {"kind": "chat", "name": "m", "url": "http://x"}
    assert build({"models": [{**m, "key_from": "K"}]}, {"K": "1"}).models[0].key() == "1"
    for bad, text in (({**m, "key": "abc"}, "never write a key"), ({**m, "key_from": "K"}, "K is not set"), ({"kind": "x"}, "kind must be"), ({"kind": "ollama"}, "model 1")):
        with pytest.raises(ValueError, match=text):
            build({"models": [bad]}, {})


def test_the_example_file_is_right(tmp_path, monkeypatch):
    from pathlib import Path
    from gateway.config import load
    text = Path("example.json").read_text()
    monkeypatch.chdir(tmp_path)
    Path("example.json").write_text(text)
    assert [m.name for m in load("example.json").models] == ["qwen2.5:3b", "qwen2.5:14b"]
