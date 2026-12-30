from examples.storm import storm


def test_storm():
    alone, failed, hits = storm()
    assert alone > 200 and failed < 15 and hits > 50
