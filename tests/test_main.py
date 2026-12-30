import json

from gateway.__main__ import main


def test_ask_and_report(tmp_path, capsys):
    f = tmp_path / "g.json"
    f.write_text(json.dumps({"models": [{"kind": "pretend", "name": "a"}], "log": str(tmp_path / "calls.db")}))
    assert main(["ask", str(f), "hi", "there"]) == 0
    assert capsys.readouterr().out == "a: hi there\n"
    main(["report", str(tmp_path / "calls.db")])
    assert "1 questions, 0 failed" in capsys.readouterr().out


def test_an_error_is_one_clear_line(tmp_path, capsys):
    f = tmp_path / "g.json"
    f.write_text('{"models": [{"kind": "magic"}]}')
    assert main(["ask", str(f), "hi"]) == 1 and "kind must be" in capsys.readouterr().err
