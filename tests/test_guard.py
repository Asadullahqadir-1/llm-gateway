from gateway.gateway import Gateway
from gateway.guard import checked, is_json, no_excuse, not_empty, shorter_than
from gateway.models import Pretend
from gateway.types import ask


def test_the_next_model_repairs_it():
    a, b = checked(Pretend("a", ["Sure! Here it is"]), is_json), checked(Pretend("b", ['```json\n{"x": 1}\n```']), is_json)
    r = Gateway([a, b])(ask("give me json"))
    assert r.model == "b" and r.tried == [("a", "the answer is not JSON")]


def test_rules():
    for text, rule in ((" ", not_empty), ("Sorry, I cannot do that.", no_excuse), ("x" * 11, shorter_than(10))):
        assert rule(Pretend(says=[text])(ask("q")))
    assert not no_excuse(Pretend(says=["The word sorry has two r"])(ask("q")))
