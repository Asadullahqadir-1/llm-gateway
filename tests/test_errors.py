import pytest

from gateway.errors import Bad, Busy, Down, from_status


@pytest.mark.parametrize("code,kind", [(429, Busy), (529, Busy), (500, Down), (401, Down), (503, Down), (400, Bad), (422, Bad)])
def test_kinds(code, kind):
    assert type(from_status(code)) is kind


def test_the_model_says_how_long():
    assert from_status(429, headers={"Retry-After": "7"}).wait == 7 and from_status(429, headers={"Retry-After": "Wed, 21 Oct"}).wait is None
