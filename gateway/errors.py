"""Three kinds of trouble. Each one needs a different reaction."""


class Trouble(Exception):
    pass


class Busy(Trouble):
    """Try the same model again a little later."""

    def __init__(self, text="busy", wait=None):
        super().__init__(text)
        self.wait = wait              # seconds, when the model told us


class Down(Trouble):
    """Try another model."""


class Bad(Trouble):
    """The question itself is wrong. No model will take it, so do not try again."""


def from_status(code, text="", headers=None):
    wait = (headers or {}).get("Retry-After") or (headers or {}).get("retry-after")
    if code in (408, 409, 429, 529) or code == 503 and wait:
        return Busy(f"{code} {text}".strip(), float(wait) if wait and str(wait).replace(".", "", 1).isdigit() else None)
    if code >= 500 or code in (401, 403, 404):
        return Down(f"{code} {text}".strip())
    return Bad(f"{code} {text}".strip())
