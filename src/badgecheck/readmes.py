"""Read the README of many repositories with batched GraphQL.

    python -m badgecheck.readmes REPOS.json OUT.jsonl      # REPOS.json: [{"repo": "owner/name", "stars": n}, ...]

Resumable: repositories already in OUT.jsonl are skipped.
"""

from __future__ import annotations

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .github import GitHub

NAMES = ["README.md", "readme.md", "Readme.md", "README.rst", "README", "README.markdown", "README.MD", "README.txt",
         "README.adoc", "README.org"]


def _query(repos: list[str]) -> str:
    parts = []
    for i, full in enumerate(repos):
        owner, name = full.split("/", 1)
        files = " ".join(f'f{j}: object(expression: {json.dumps("HEAD:" + n)}) {{ ... on Blob {{ text byteSize }} }}'
                         for j, n in enumerate(NAMES))
        parts.append(f'r{i}: repository(owner: {json.dumps(owner)}, name: {json.dumps(name)}) '
                     f'{{ nameWithOwner stargazerCount isArchived pushedAt {files} }}')
    return "query {" + " ".join(parts) + "}"


def fetch(repos_json: str, out: str, batch: int = 20, workers: int = 4) -> None:
    repos = json.loads(Path(repos_json).read_text())
    done = set()
    if Path(out).exists():
        for line in open(out):
            done.add(json.loads(line)["asked"])
    todo = [r["repo"] for r in repos if r["repo"] not in done]
    stars = {r["repo"]: r.get("stars") for r in repos}
    chunks = [todo[i:i + batch] for i in range(0, len(todo), batch)]
    gh = GitHub()

    def work(chunk):
        try:
            data = gh.graphql(_query(chunk)).get("data") or {}
        except Exception:
            if len(chunk) == 1:
                return [{"asked": chunk[0], "error": True}]
            mid = len(chunk) // 2
            return work(chunk[:mid]) + work(chunk[mid:])
        rows = []
        for i, full in enumerate(chunk):
            n = data.get(f"r{i}")
            if n is None:
                rows.append({"asked": full, "missing": True})
                continue
            row = {"asked": full, "repo": n["nameWithOwner"], "stars": n["stargazerCount"] or stars.get(full),
                   "archived": n["isArchived"], "pushed": n["pushedAt"], "name": None, "text": None}
            for j, name in enumerate(NAMES):
                f = n.get(f"f{j}")
                if f and f.get("text") is not None:
                    row["name"], row["text"], row["bytes"] = name, f["text"], f.get("byteSize")
                    break
            rows.append(row)
        return rows

    with open(out, "a") as fh, ThreadPoolExecutor(workers) as ex:
        for n, rows in enumerate(ex.map(work, chunks), 1):
            for r in rows:
                fh.write(json.dumps(r) + "\n")
            fh.flush()
            if n % 50 == 0:
                print(f"  {n}/{len(chunks)}", file=sys.stderr, flush=True)


if __name__ == "__main__":
    fetch(sys.argv[1], sys.argv[2])
