"""python -m gateway.server example.json   Any app that can use a chat server can now use the gateway."""
import json
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .config import load
from .errors import Bad
from .limits import TooMuch
from .errors import Trouble
from .report import report
from .stream import events
from .types import Ask


def read(body):
    """The question out of a request, or an error that says what is missing."""
    ms = body.get("messages") if isinstance(body, dict) else None
    if not isinstance(ms, list) or not ms or not all(isinstance(m, dict) and isinstance(m.get("content"), str) and m.get("role") in ("system", "user", "assistant") for m in ms):
        raise Bad("messages must be a list of {role, content}")
    t, n = body.get("temperature", 0), body.get("max_tokens", 512)
    if type(t) not in (int, float) or not 0 <= t <= 2 or type(n) is not int or not 1 <= n <= 32_000:
        raise Bad("temperature must be 0 to 2 and max_tokens 1 to 32000")
    return Ask([{"role": m["role"], "content": m["content"]} for m in ms], float(t), n, str(body.get("user") or "nobody")[:80])


def handler(gate):
    class Handler(BaseHTTPRequestHandler):
        def reply(self, code, body, headers=()):
            raw = json.dumps(body, ensure_ascii=False).encode()
            self.send_response(code)
            for k, v in (("Content-Type", "application/json"), ("Content-Length", str(len(raw))), *headers):
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self):
            if self.path == "/health":
                return self.reply(200, {m.name: gate.breakers[m.name].state for m in gate.models})
            if self.path == "/report" and gate.log:
                return self.reply(200, report(gate.log))
            self.reply(404, {"error": "not found"})

        def do_POST(self):
            size = int(self.headers.get("Content-Length") or 0)
            if self.path != "/v1/chat/completions":
                return self.reply(404, {"error": "not found"})
            if size > 2_000_000:
                return self.reply(413, {"error": "too long"})
            try:
                try:
                    body = json.loads(self.rfile.read(size))
                    a = read(body)
                except ValueError:
                    raise Bad("this is not JSON") from None
                r = gate(a)
            except Bad as e:
                return self.reply(400, {"error": str(e)})
            except TooMuch as e:
                return self.reply(429, {"error": str(e)}, [("Retry-After", str(max(1, round(e.wait))))])
            except Trouble as e:
                return self.reply(502, {"error": str(e)})
            if body.get("stream") is True:
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.end_headers()
                for e in events(r):
                    self.wfile.write(e.encode())
                return
            self.reply(200, {"object": "chat.completion", "created": int(time.time()), "model": r.model, "choices": [{"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": r.text}}],
                             "usage": {"prompt_tokens": r.tokens_in, "completion_tokens": r.tokens_out, "total_tokens": r.tokens_in + r.tokens_out}},
                       [("X-Cache", "hit" if r.cached else "miss"), ("X-Tried", str(len(r.tried) + 1))])

        def log_message(self, *a):
            pass
    return Handler


def serve(gate, port=8020):
    return ThreadingHTTPServer(("127.0.0.1", port), handler(gate))


if __name__ == "__main__":
    print("http://localhost:8020/v1")
    serve(load(sys.argv[1])).serve_forever()
