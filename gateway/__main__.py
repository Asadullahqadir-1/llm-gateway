"""python -m gateway ask example.json "question"   or   python -m gateway report calls.db"""
import argparse
import sys

from .config import load
from .errors import Trouble
from .log import Log
from .report import report, table
from .types import ask


def main(args=None):
    p = argparse.ArgumentParser(prog="gateway")
    p.add_argument("what", choices=["ask", "report"])
    p.add_argument("file")
    p.add_argument("question", nargs="*")
    o = p.parse_args(args)
    if o.what == "report":
        print(table(report(Log(o.file))))
        return 0
    try:
        r = load(o.file)(ask(" ".join(o.question)))
    except (Trouble, ValueError) as e:
        print(f"This did not work. {e}", file=sys.stderr)
        return 1
    print(r.text)
    print(f"[{r.model}{', from the cache' if r.cached else f', {r.seconds:.2f} s'}, {r.tokens_in} + {r.tokens_out} tokens]", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
