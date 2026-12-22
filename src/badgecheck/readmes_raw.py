"""Read the README of many repositories as plain files (one small request each, no API quota).

    python -m badgecheck.readmes_raw REPOS.json OUT.jsonl

Appends to the same OUT.jsonl as badgecheck.readmes and skips repositories already there.
"""

from __future__ import annotations

import json
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

from .github import token
from .readmes import NAMES

local = threading.local()


def session() -> requests.Session:
    if not hasattr(local, "s"):
        local.s = requests.Session()
        local.s.headers.update({"Authorization": f"token {token()}", "User-Agent": "badgecheck-census"})
    return local.s


def read_one(repo: dict) -> dict:
    row = {"asked": repo["repo"], "repo": repo["repo"], "stars": repo.get("stars"), "pushed": repo.get("pushed_at"),
           "name": None, "text": None}
    for name in NAMES:
        for attempt in range(5):
            try:
                r = session().get(f"https://raw.githubusercontent.com/{repo['repo']}/HEAD/{name}", timeout=40)
            except requests.RequestException:
                time.sleep(5 * (attempt + 1))
                continue
            if r.status_code == 429 or r.status_code >= 500:
                time.sleep(min(120, int(r.headers.get("Retry-After", 15 * (attempt + 1)))))
                continue
            break
        else:
            row["error"] = True
            return row
        if r.status_code == 200:
            r.encoding = "utf-8"
            row["name"], row["text"] = name, r.text
            return row
        if r.status_code != 404:
            row["error"] = r.status_code
            return row
    return row


def fetch(repos_json: str, out: str, workers: int = 40) -> None:
    repos = json.loads(Path(repos_json).read_text())
    done = set()
    if Path(out).exists():
        for line in open(out):
            done.add(json.loads(line)["asked"])
    todo = [r for r in repos if r["repo"] not in done]
    with open(out, "a") as fh, ThreadPoolExecutor(workers) as ex:
        for n, row in enumerate(ex.map(read_one, todo), 1):
            fh.write(json.dumps(row) + "\n")
            if n % 500 == 0:
                fh.flush()
                print(f"  {n}/{len(todo)}", file=sys.stderr, flush=True)


if __name__ == "__main__":
    fetch(sys.argv[1], sys.argv[2])
