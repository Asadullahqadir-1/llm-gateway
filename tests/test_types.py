from gateway.types import ask


def test_key():
    assert ask("a", user="x").key == ask("a", user="y").key != ask("b").key and ask("a").key != ask("a", temperature=1).key
