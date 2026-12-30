import json
import threading
import urllib.error
import urllib.request

import pytest

from gateway.config import build
from gateway.errors import Down
from gateway.server import serve


@pytest.fixture
def server():
    g = build({"models": [{"kind": "pretend", "name": "a"}], "cache": {}, "rate": {"burst": 3, "per_minute": 1}})
    s = serve(g, 0)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    yield g, f"http://127.0.0.1:{s.server_port}"
    s.shutdown()


def post(url, body):
    return urllib.request.urlopen(urllib.request.Request(url + "/v1/chat/completions", json.dumps(body).encode(), method="POST"))


HI = {"messages": [{"role": "user", "content": "hi"}]}


def test_answer_and_cache(server):
    _, url = server
    a, b = post(url, HI), post(url, HI)
    assert json.load(a)["choices"][0]["message"]["content"] == "a: hi" and (a.headers["X-Cache"], b.headers["X-Cache"]) == ("miss", "hit")
    assert json.load(urllib.request.urlopen(url + "/health")) == {"a": "closed"}
    assert json.load(urllib.request.urlopen(url + "/report"))["from cache"] == 1


@pytest.mark.parametrize("body", [{}, [], {"messages": []}, {"messages": [{"role": "king", "content": "x"}]}, {**HI, "temperature": 9}, {**HI, "max_tokens": "many"}])
def test_wrong_questions(server, body):
    with pytest.raises(urllib.error.HTTPError) as e:
        post(server[1], body)
    assert e.value.code == 400


def test_too_fast_and_down(server):
    g, url = server
    g.models[0].says = [Down("off")]
    with pytest.raises(urllib.error.HTTPError) as e:
        post(url, HI)
    assert e.value.code == 502
    post(url, HI), post(url, HI)
    with pytest.raises(urllib.error.HTTPError) as e:
        post(url, HI)
    assert e.value.code == 429 and int(e.value.headers["Retry-After"]) > 50
