"""badgecheck: do the badges in this README still say something?

    badgecheck README.md [--json] [--offline]

Each badge image is requested once. Exit status: 0 every badge answers, 1 at least one does not, 2 no file.
"""

from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .extract import badges
from .verdict import verdict

EXPLAIN = {
    "unreachable": "the host does not answer",
    "gone": "the host answers 404 or 410",
    "unclear": "could not tell (the host refused the request or is rate limited)",
    "not-an-image": "a web page comes back where the picture should be",
    "says-nothing": "the badge is drawn but has nothing to report",
}


def check(text: str, offline: bool = False) -> list[dict]:
    found = badges(text)
    if offline:
        results = [None] * len(found)
    else:
        from .probe import probe
        with ThreadPoolExecutor(8) as ex:
            results = list(ex.map(probe, [b["url"] for b in found]))
    rows = []
    for b, res in zip(found, results):
        row = {"url": b["url"], "service": b["service"], "verdict": None, "message": None, "status": None, "note": None}
        if res is not None:
            row["verdict"] = verdict(res, static=bool(b.get("static")), service=b["service"])
            row["message"], row["status"] = res.get("message"), res.get("status")
            if res.get("final_host"):
                row["note"] = f'redirects to {res["final_host"]}'
        if b.get("static") and b.get("claims_a_live_fact"):
            row["note"] = "a fixed picture: it will say this whatever happens to the project"
        rows.append(row)
    return rows


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="badgecheck")
    p.add_argument("readme")
    p.add_argument("--json", action="store_true")
    p.add_argument("--offline", action="store_true", help="list the badges without requesting them")
    a = p.parse_args(argv)
    try:
        text = Path(a.readme).read_text(errors="replace")
    except OSError as e:
        print(f"{a.readme}: {e.strerror}", file=sys.stderr)
        return 2
    rows = check(text, a.offline)
    broken = [r for r in rows if r["verdict"] not in (None, "ok", "unclear")]
    if a.json:
        print(json.dumps(rows, indent=1))
    else:
        for r in rows:
            label = r["verdict"] or "listed"
            shown = r["message"] or (EXPLAIN.get(r["verdict"] or "", "") if r["verdict"] != "ok" else "")
            print(f'{label:<13} {r["service"]:<18} {shown or ""}'.rstrip())
            if r["verdict"] not in (None, "ok") or r["note"]:
                print(f'{"":<13} {r["url"]}' + (f'   ({r["note"]})' if r["note"] else ""))
        fixed = sum(1 for r in rows if r["note"] and r["note"].startswith("a fixed picture"))
        print(f"\n{len(rows)} badge(s)" + ("" if a.offline else f", {len(broken)} no longer say anything")
              + (f", {fixed} fixed picture(s) stating a live fact" if fixed else ""))
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
