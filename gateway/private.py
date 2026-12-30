"""Hide private data before the question leaves, put it back into the answer."""
import re

WHAT = {
    "EMAIL": r"[\w.+-]+@[\w-]+\.[\w.-]*\w",
    "CNIC": r"\b\d{5}-\d{7}-\d\b",
    "CARD": r"\b(?:\d[ -]?){13,16}\b",
    "PHONE": r"(?:\+92|\b0)3\d{2}[- ]?\d{7}\b",
    "KEY": r"\b(?:sk|pk|ghp|gho|xox[bp])[-_][\w-]{16,}\b",
}


def luhn(text):
    d = [int(c) for c in text if c.isdigit()][::-1]
    return len(d) >= 13 and sum(x if i % 2 == 0 else x * 2 - 9 * (x > 4) for i, x in enumerate(d)) % 10 == 0


class Hide:
    def __init__(self):
        self.names = {}

    def text(self, t):
        for kind, shape in WHAT.items():
            def swap(m, kind=kind):
                if kind == "CARD" and not luhn(m.group()):
                    return m.group()
                return self.names.setdefault(m.group(), f"[{kind}_{sum(v.startswith('[' + kind) for v in self.names.values()) + 1}]")
            t = re.sub(shape, swap, t)
        return t

    def back(self, t):
        for real, name in self.names.items():
            t = t.replace(name, real)
        return t


def private(model):
    """The same model, but it never sees private data."""
    class Private(type(model)):
        def __call__(self, a):
            h = Hide()
            clean = type(a)([{**m, "content": h.text(m["content"])} for m in a.messages], a.temperature, a.max_tokens, a.user, a.tags)
            r = model(clean)
            r.text = h.back(r.text)
            return r
    p = object.__new__(Private)
    p.__dict__ = model.__dict__
    return p
