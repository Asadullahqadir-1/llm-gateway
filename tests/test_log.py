import pytest

from gateway.cache import Cache
from gateway.errors import Bad
from gateway.gateway import Gateway
from gateway.log import Log
from gateway.models import Pretend
from gateway.types import ask


def test_log():
    log = Log()
    g = Gateway([Pretend("a", ["one", Bad("no")])], cache=Cache(), log=log)
    g(ask("secret text", user="u")), g(ask("secret text", user="v"))
    with pytest.raises(Bad):
        g(ask("x"))
    assert log.rows("select user, model, ok, cached, why from call") == [("u", "a", 1, 0, ""), ("v", "a", 1, 1, ""), ("nobody", "", 0, 0, "Bad: no")]
    assert "secret" not in str(log.rows("select * from call"))
