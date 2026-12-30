from gateway.models import Pretend
from gateway.private import Hide, private
from gateway.types import ask


def test_hidden_and_back():
    m = Pretend("cloud")
    r = private(m)(ask("Write to ali@example.com and call 0300-1234567, then ali@example.com again"))
    assert m.asked[0].text == "Write to [EMAIL_1] and call [PHONE_1], then [EMAIL_1] again"
    assert "ali@example.com and call 0300-1234567" in r.text


def test_only_real_cards():
    h = Hide()
    assert h.text("4111 1111 1111 1111") == "[CARD_1]" and h.text("order 1234567890123456") == "order 1234567890123456"
