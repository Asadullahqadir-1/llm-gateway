"""What goes in and what comes out."""
import hashlib
import json
from dataclasses import dataclass, field


@dataclass
class Ask:
    messages: list
    temperature: float = 0.
    max_tokens: int = 512
    user: str = "nobody"
    tags: dict = field(default_factory=dict)

    @property
    def key(self):
        """The same for the same question. The user and the tags do not change the answer."""
        return hashlib.sha256(json.dumps([self.messages, self.temperature, self.max_tokens], sort_keys=True).encode()).hexdigest()

    @property
    def text(self):
        return "\n".join(m["content"] for m in self.messages)


@dataclass
class Reply:
    text: str
    model: str = ""
    tokens_in: int = 0
    tokens_out: int = 0
    seconds: float = 0.
    cost: float = 0.
    cached: bool = False
    tried: list = field(default_factory=list)


def ask(text, **more):
    return Ask([{"role": "user", "content": text}], **more)
