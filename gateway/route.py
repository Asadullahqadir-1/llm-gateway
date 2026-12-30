"""Easy questions go to a small model, hard ones to a big one."""
import re

from .models import guess

HARD = re.compile(r"\b(prove|step by step|analy[sz]e|compare|refactor|debug|design|architecture|why does|optimi[sz]e|translate|summari[sz]e)\b", re.I)


def hardness(a):
    """0 to 1: long, with code, with several questions, or with words that ask for thinking."""
    t = a.messages[-1]["content"]
    return min(1., .35 * bool(HARD.search(t)) + .25 * ("```" in t or bool(re.search(r"[{};]\s*$", t, re.M))) + min(.3, guess(a.text) / 4000) + .1 * min(3, max(0, t.count("?") - 1)))


def by_quality(models, a, step=.3):
    """The weakest model that is good enough comes first, better ones after it, worse ones only in need."""
    fits = [m for m in models if guess(a.text) + a.max_tokens <= m.room]
    want = a.tags.get("quality") or 1 + int(hardness(a) / step)
    good = sorted((m for m in fits if m.quality >= want), key=lambda m: (m.quality, m.price_out))
    return good + sorted((m for m in fits if m.quality < want), key=lambda m: -m.quality)
