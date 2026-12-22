"""Small GitHub client: repository list by stars, and batched file reads over GraphQL."""

from __future__ import annotations

import json
import os
import subprocess
import time

import requests

API = "https://api.github.com"


def token() -> str:
    tok = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not tok:
        tok = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, check=True).stdout.strip()
    return tok


class GitHub:
    def __init__(self) -> None:
        self.s = requests.Session()
        self.s.headers.update({"Authorization": f"Bearer {token()}", "Accept": "application/vnd.github+json",
                               "User-Agent": "badgecheck-census"})

    def _get(self, url: str, params: dict | None = None) -> requests.Response:
        for attempt in range(8):
            try:
                r = self.s.get(url, params=params, timeout=60)
            except requests.RequestException:
                time.sleep(20 * (attempt + 1))  # network dropped: wait and try again
                continue
            if r.status_code in (403, 429) and ("rate limit" in r.text.lower() or "secondary" in r.text.lower()):
                reset = int(r.headers.get("x-ratelimit-reset", time.time() + 60))
                wait = max(10, min(120, reset - time.time() + 2)) if r.headers.get("x-ratelimit-remaining") == "0" else 30 * (attempt + 1)
                time.sleep(wait)
                continue
            if r.status_code >= 500:
                time.sleep(5 * (attempt + 1))
                continue
            return r
        raise RuntimeError(f"request failed after retries: {url}")

    def search_repos(self, q: str, pages: int = 10) -> list[dict]:
        out = []
        for page in range(1, pages + 1):
            r = self._get(f"{API}/search/repositories", {"q": q, "sort": "stars", "order": "desc",
                                                          "per_page": 100, "page": page})
            if r.status_code != 200:
                break
            items = r.json().get("items", [])
            out += items
            if len(items) < 100:
                break
            time.sleep(2.1)
        return out

    def search_code(self, q: str, page: int) -> dict:
        r = self._get(f"{API}/search/code", {"q": q, "per_page": 100, "page": page})
        time.sleep(6.5)  # code search: 10 requests per minute
        return r.json() if r.status_code == 200 else {"items": [], "error": r.status_code}

    def graphql(self, query: str) -> dict:
        for attempt in range(8):
            try:
                r = self.s.post(f"{API}/graphql", json={"query": query}, timeout=120)
            except requests.RequestException:
                time.sleep(20 * (attempt + 1))
                continue
            if r.status_code == 200:
                data = r.json()
                errs = data.get("errors") or []
                if any(e.get("type") == "RATE_LIMITED" for e in errs):
                    time.sleep(60)
                    continue
                return data
            if r.status_code in (403, 429, 502, 503, 504):
                time.sleep(15 * (attempt + 1))
                continue
            r.raise_for_status()
        raise RuntimeError("graphql failed")


def top_repos(gh: GitHub, n: int) -> list[dict]:
    """The n most-starred non-archived public repositories (search returns at most 1,000 per query)."""
    seen: dict[str, dict] = {}
    upper = None
    while len(seen) < n:
        q = "archived:false is:public " + (f"stars:1000..{upper}" if upper else "stars:>1000")
        items = gh.search_repos(q)
        if not items:
            break
        for it in items:
            seen.setdefault(it["full_name"], {"repo": it["full_name"], "stars": it["stargazers_count"],
                                              "fork": it["fork"], "language": it["language"],
                                              "default_branch": it["default_branch"],
                                              "pushed_at": it["pushed_at"]})
        low = items[-1]["stargazers_count"]
        upper = low if upper != low else low - 1
        print(f"  {len(seen)} repos, down to {low} stars", flush=True)
    return sorted(seen.values(), key=lambda r: -r["stars"])[:n]


def dump(path: str, obj) -> None:
    with open(path, "w") as f:
        json.dump(obj, f, indent=1)
