import json

from badgecheck.cli import check, main

README = """
[![npm](https://img.shields.io/npm/v/pkg.svg)](https://www.npmjs.com/package/pkg)
![build](https://img.shields.io/badge/build-passing-green)
![shot](docs/screenshot.png)
"""


def test_offline_lists_badges_without_requests(tmp_path, capsys):
    f = tmp_path / "README.md"
    f.write_text(README)
    rows = check(README, offline=True)
    assert [r["service"] for r in rows] == ["shields.io", "shields.io"]
    assert rows[0]["verdict"] is None and rows[1]["note"].startswith("a fixed picture")
    assert main([str(f), "--offline"]) == 0
    out = capsys.readouterr().out
    assert "2 badge(s), 1 fixed picture(s) stating a live fact" in out
    assert main([str(f), "--offline", "--json"]) == 0
    assert len(json.loads(capsys.readouterr().out)) == 2
    assert main([str(tmp_path / "nope.md")]) == 2


def test_verdicts_come_from_what_the_request_returned(monkeypatch):
    import badgecheck.probe as probe_module
    answers = {"https://img.shields.io/npm/v/pkg.svg": {"status": 200, "type": "image/svg+xml", "message": "npm: package not found", "error": None},
               "https://img.shields.io/badge/build-passing-green": {"status": 200, "type": "image/svg+xml", "message": "build: passing", "error": None}}
    monkeypatch.setattr(probe_module, "probe", lambda url: answers[url])
    rows = check(README)
    assert [r["verdict"] for r in rows] == ["says-nothing", "ok"]
