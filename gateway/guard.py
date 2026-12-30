"""Rules for answers. A bad answer counts like a failure, so the next model gets a chance."""
import json
import re

from .errors import Down


class BadAnswer(Down):
    pass


def not_empty(r):
    return "" if r.text.strip() else "the answer is empty"


def is_json(r):
    try:
        json.loads(re.sub(r"^```(?:json)?|```$", "", r.text.strip(), flags=re.M))
        return ""
    except ValueError:
        return "the answer is not JSON"


def no_excuse(r):
    return "the model only made an excuse" if re.match(r"\s*(i'?m sorry|sorry|as an ai|i cannot|i can'?t)\b", r.text, re.I) and len(r.text) < 200 else ""


def shorter_than(n):
    return lambda r: f"longer than {n} letters" if len(r.text) > n else ""


def checked(model, *rules):
    """The same model, but every answer must follow the rules."""
    class Checked(type(model)):
        def __call__(self, a):
            r = model(a)
            for rule in rules:
                if why := rule(r):
                    raise BadAnswer(why)
            return r
    c = object.__new__(Checked)
    c.__dict__ = model.__dict__
    return c
