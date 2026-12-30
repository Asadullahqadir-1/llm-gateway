"""Models. Each one has a name, prices per million tokens and a call."""
import json
import urllib.error
import urllib.request

from .errors import Down, from_status
from .types import Reply


def guess(text):
    """About four letters are one token."""
    return max(1, len(text) // 4)


class Model:
    def __init__(self, name, price_in=0., price_out=0., quality=1, room=8000):
        self.name, self.price_in, self.price_out, self.quality, self.room = name, price_in, price_out, quality, room

    def cost(self, tokens_in, tokens_out):
        return (tokens_in * self.price_in + tokens_out * self.price_out) / 1e6

    def finish(self, text, a, tokens_in=None, tokens_out=None):
        i, o = tokens_in or guess(a.text), tokens_out or guess(text)
        return Reply(text, self.name, i, o, cost=self.cost(i, o))


class Pretend(Model):
    """Says the prepared things. An error in the list is raised. After the list it repeats the question."""

    def __init__(self, name="pretend", says=(), **more):
        super().__init__(name, **more)
        self.says, self.asked = list(says), []

    def __call__(self, a):
        self.asked.append(a)
        x = self.says.pop(0) if self.says else f"{self.name}: {a.messages[-1]['content']}"
        if isinstance(x, Exception):
            raise x
        return self.finish(x, a)


def post(url, body, headers=(), seconds=120, opener=urllib.request.urlopen):
    q = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json", **dict(headers)})
    try:
        with opener(q, timeout=seconds) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise from_status(e.code, e.read(300).decode(errors="replace"), e.headers) from e
    except (urllib.error.URLError, TimeoutError, ConnectionError, ValueError) as e:
        raise Down(f"{url}: {e}") from e


class Ollama(Model):
    def __init__(self, name, url="http://localhost:11434", send=post, **more):
        super().__init__(name, **more)
        self.url, self.send = url, send

    def __call__(self, a):
        got = self.send(self.url + "/api/chat", {"model": self.name, "messages": a.messages, "stream": False, "options": {"temperature": a.temperature, "num_predict": a.max_tokens}})
        return self.finish(got["message"]["content"], a, got.get("prompt_eval_count"), got.get("eval_count"))


class ChatServer(Model):
    """vLLM, LM Studio, llama.cpp and many others. The key is read when it is needed and never printed."""

    def __init__(self, name, url, key=None, send=post, **more):
        super().__init__(name, **more)
        self.url, self.key, self.send = url.rstrip("/"), key, send

    def __repr__(self):
        return f"ChatServer({self.name!r}, {self.url!r})"

    def __call__(self, a):
        key = self.key() if callable(self.key) else self.key
        got = self.send(self.url + "/chat/completions", {"model": self.name, "messages": a.messages, "temperature": a.temperature, "max_tokens": a.max_tokens},
                        {"Authorization": f"Bearer {key}"} if key else {})
        use = got.get("usage") or {}
        return self.finish(got["choices"][0]["message"]["content"] or "", a, use.get("prompt_tokens"), use.get("completion_tokens"))
