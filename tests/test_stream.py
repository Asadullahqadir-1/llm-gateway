import json

import pytest

from gateway.stream import pieces

from test_server import HI, post, server


@pytest.mark.parametrize("text", ["", "one", "one two  three\nfour five ", "یہ ایک جملہ ہے۔ اور دوسرا"])
def test_nothing_is_lost(text):
    assert "".join(pieces(text)) == text


def test_stream(server):
    lines = [x[6:] for x in post(server[1], {**HI, "stream": True}).read().decode().split("\n\n") if x]
    assert lines[-1] == "[DONE]" and "".join(json.loads(x)["choices"][0]["delta"].get("content", "") for x in lines[:-1]) == "a: hi"
