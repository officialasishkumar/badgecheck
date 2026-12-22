"""Ask for each badge image and record what comes back.

    python -m badgecheck.probe READMES.jsonl OUT.json [READMES_TO_SAMPLE] [MAX_BADGES]

A random sample of READMEs is drawn (fixed seed) and every badge in them is requested once. Requests are spread
out per host. Resumable: URLs already in OUT.json are not requested again.
"""

from __future__ import annotations

import json
import random
import re
import sys
import threading
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlsplit

import requests

from .extract import badges

AGENT = "badgecheck-census (one-off research on README badges; github.com/officialasishkumar)"
TITLE = re.compile(r"<title>([^<]{1,200})</title>", re.I)
ARIA = re.compile(r'aria-label="([^"]{1,200})"')
TEXT = re.compile(r"<text\b[^>]*>([^<]{1,120})</text>")
PER_HOST = defaultdict(lambda: threading.Semaphore(3))
PER_HOST["img.shields.io"] = threading.Semaphore(8)
local = threading.local()


def session() -> requests.Session:
    if not hasattr(local, "s"):
        local.s = requests.Session()
        local.s.headers.update({"User-Agent": AGENT, "Accept": "image/svg+xml,image/*;q=0.9,*/*;q=0.5"})
    return local.s


def svg_message(body: str) -> str | None:
    """The words a badge shows, e.g. 'build: passing'."""
    for pattern in (ARIA, TITLE):
        m = pattern.search(body)
        if m and m.group(1).strip():
            return m.group(1).strip()
    words = []
    for t in TEXT.findall(body):
        t = t.strip()
        if t and (not words or words[-1] != t):       # badges draw each word twice (text and its shadow)
            words.append(t)
    return ": ".join(words[:2]) if words else None


def probe(url: str) -> dict:
    host = (urlsplit(url).hostname or "").lower()
    out: dict = {"status": None, "error": None}
    with PER_HOST[host]:
        for attempt in range(2):
            try:
                r = session().get(url, timeout=20, allow_redirects=True, stream=True)
                body = r.raw.read(20000, decode_content=True)
                r.close()
            except requests.exceptions.SSLError:
                out["error"] = "tls"
            except requests.exceptions.ConnectionError as e:
                text = str(e).lower()
                out["error"] = "dns" if ("name or service not known" in text or "nodename nor servname" in text
                                         or "failed to resolve" in text or "name resolution" in text) else "connection"
            except requests.exceptions.Timeout:
                out["error"] = "timeout"
            except requests.RequestException:
                out["error"] = "request"
            else:
                ctype = (r.headers.get("content-type") or "").split(";")[0].strip().lower()
                final = (urlsplit(r.url).hostname or "").lower()
                out = {"status": r.status_code, "error": None, "type": ctype, "final_host": final if final != host else None}
                text = body.decode("utf-8", "replace")
                if "svg" in ctype or text.lstrip().startswith(("<svg", "<?xml")):
                    out["message"] = svg_message(text)
                if r.status_code in (429, 502, 503, 504) and attempt == 0:
                    time.sleep(10)
                    continue
                break
            time.sleep(2)
        time.sleep(0.15)
    return out


def per_readme(readmes: str) -> dict[str, list[dict]]:
    """repo -> its badges, for every README that has any."""
    out: dict[str, list[dict]] = {}
    for line in open(readmes):
        r = json.loads(line)
        if r.get("text"):
            b = badges(r["text"])
            if b:
                out[r["repo"]] = b
    return out


def main(readmes: str, out: str, sample: str = "8000", max_badges: str = "50") -> None:
    """Request every badge of a random sample of READMEs.

    Sampling whole READMEs (not URLs) keeps the per-README results unbiased. READMEs with more than MAX_BADGES
    badges are lists of other projects' badges; they are counted in the census but not requested.
    """
    repos = per_readme(readmes)
    eligible = sorted(r for r, b in repos.items() if len(b) <= int(max_badges))
    rng = random.Random(20261222)
    picked = eligible if len(eligible) <= int(sample) else sorted(rng.sample(eligible, int(sample)))
    urls: dict[str, str] = {}
    for r in picked:
        for b in repos[r]:
            urls.setdefault(b["url"], b["service"])
    path = Path(out)
    res = json.loads(path.read_text()) if path.exists() else {"results": {}}
    if res.get("sampled_repos") and res.get("sample_size") == int(sample):
        picked = [r for r in res["sampled_repos"] if r in repos]      # keep the sample of an earlier run
        urls = {}
        for r in picked:
            for b in repos[r]:
                urls.setdefault(b["url"], b["service"])
    res.update({"readmes_with_badges": len(repos), "eligible": len(eligible), "sampled_repos": picked,
                "sample_size": int(sample)})
    todo = [u for u in urls if u not in res["results"]]
    rng.shuffle(todo)                                   # mix hosts so no single one is hit in a burst
    print(f"{len(picked)} READMEs sampled of {len(eligible)}; {len(urls)} distinct badge URLs, {len(todo)} to request",
          file=sys.stderr, flush=True)
    with ThreadPoolExecutor(48) as ex:
        for n, (u, r) in enumerate(zip(todo, ex.map(probe, todo)), 1):
            res["results"][u] = r
            if n % 1000 == 0:
                print(f"  {n}/{len(todo)}", file=sys.stderr, flush=True)
                path.write_text(json.dumps(res))
    path.write_text(json.dumps(res))
    print(len(res["results"]), "badge URLs requested in total")


if __name__ == "__main__":
    main(*sys.argv[1:5])
