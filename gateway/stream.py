"""Send an answer in pieces, so that people see something at once."""
import json
import re


def pieces(text, size=3):
    """The text in small groups of words. Nothing is lost: joined again it is the same text."""
    words = re.findall(r"\s*\S+\s*$|\s*\S+", text) or [text]
    for i in range(0, len(words), size):
        yield "".join(words[i:i + size])


def events(r):
    """The common format for streams. The gateway has the whole answer before it sends the first piece: only so can it still switch the model or check the answer."""
    for p in pieces(r.text):
        yield "data: " + json.dumps({"object": "chat.completion.chunk", "model": r.model, "choices": [{"index": 0, "delta": {"content": p}, "finish_reason": None}]}, ensure_ascii=False) + "\n\n"
    yield "data: " + json.dumps({"object": "chat.completion.chunk", "model": r.model, "choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}]}) + "\n\n"
    yield "data: [DONE]\n\n"
