import io
import urllib.error

import pytest

from gateway.errors import Bad, Busy, Down
from gateway.models import Ollama, Pretend, post
from gateway.types import ask


def test_cost():
    r = Pretend("a", ["x" * 400], price_in=1., price_out=2.)(ask("y" * 4000))
    assert (r.tokens_in, r.tokens_out) == (1000, 100) and r.cost == pytest.approx(.0012)


def test_ollama():
    sent = []

    def send(url, body):
        sent.append((url, body))
        return {"message": {"content": "hi"}, "prompt_eval_count": 7, "eval_count": 2}
    r = Ollama("qwen", send=send)(ask("hello", max_tokens=9))
    assert (r.text, r.tokens_in, r.tokens_out) == ("hi", 7, 2) and sent[0][1]["options"]["num_predict"] == 9


def test_web_errors():
    def fails(code):
        def opener(q, timeout):
            raise urllib.error.HTTPError(q.full_url, code, "x", {}, io.BytesIO(b"why"))
        return opener
    for code, kind in ((429, Busy), (500, Down), (400, Bad)):
        with pytest.raises(kind, match="why"):
            post("http://x", {}, opener=fails(code))

    def away(q, timeout):
        raise urllib.error.URLError("no route")
    with pytest.raises(Down, match="no route"):
        post("http://x", {}, opener=away)


def test_chat_server():
    from gateway.models import ChatServer
    sent = []

    def send(url, body, headers):
        sent.append((url, headers))
        return {"choices": [{"message": {"content": "ok"}}], "usage": {"prompt_tokens": 3, "completion_tokens": 1}}
    m = ChatServer("m", "http://localhost:1234/v1/", key=lambda: "s3cret", send=send)
    assert m(ask("x")).tokens_in == 3 and sent[0] == ("http://localhost:1234/v1/chat/completions", {"Authorization": "Bearer s3cret"})
    assert "s3cret" not in repr(m)
