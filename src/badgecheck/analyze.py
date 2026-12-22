"""Census numbers.

    python -m badgecheck.analyze READMES.jsonl PROBE.json OUT_DIR

Writes OUT_DIR/summary.json (counts only; no repository names).
"""

from __future__ import annotations

import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlsplit

from .extract import badges
from .verdict import ci_state, verdict

BUILD_SERVICES = {"GitHub Actions", "Travis CI (.org)", "Travis CI (.com)", "CircleCI", "AppVeyor", "Azure Pipelines",
                  "GitLab", "Cirrus CI", "Buildkite", "Semaphore", "Drone", "Bitrise"}
BROKEN = ("unreachable", "gone", "not-an-image", "says-nothing")


def pct(a: float, b: float) -> float:
    return round(100 * a / b, 1) if b else 0.0


def main(readmes: str, probe_json: str, out_dir: str) -> None:
    c: Counter = Counter()
    per_readme: list[int] = []
    service_badges: Counter = Counter()
    service_readmes: Counter = Counter()
    upstream: Counter = Counter()
    by_year: dict[str, Counter] = defaultdict(Counter)
    repos: dict[str, dict] = {}
    for line in open(readmes):
        r = json.loads(line)
        c["repositories asked"] += 1
        if r.get("missing") or r.get("error"):
            c["repository gone or unreadable"] += 1
            continue
        if not r.get("text"):
            c["no README found"] += 1
            continue
        c["READMEs"] += 1
        b = badges(r["text"])
        year = (r.get("pushed") or "")[:4]
        by_year[year]["READMEs"] += 1
        if not b:
            continue
        repos[r["repo"]] = {"badges": b, "year": year, "stars": r.get("stars") or 0}
        c["READMEs with a badge"] += 1
        by_year[year]["with a badge"] += 1
        c["badges"] += len(b)
        per_readme.append(len(b))
        c["READMEs with more than 50 badges"] += len(b) > 50
        seen = set()
        for x in b:
            service_badges[x["service"]] += 1
            seen.add(x["service"])
            if x["service"] == "shields.io":
                if x["static"]:
                    c["shields fixed pictures"] += 1
                    c["shields fixed pictures that state a live fact"] += x["claims_a_live_fact"]
                else:
                    c["shields live badges"] += 1
                    upstream[x["upstream"]] += 1
        c["READMEs with a fixed picture that states a live fact"] += any(
            x["service"] == "shields.io" and x.get("static") and x.get("claims_a_live_fact") for x in b)
        for s in seen:
            service_readmes[s] += 1

    probe = json.loads(Path(probe_json).read_text()) if Path(probe_json).exists() else {"results": {}, "sampled_repos": []}
    results = probe["results"]
    v: Counter = Counter()
    by_service: dict[str, Counter] = defaultdict(Counter)
    by_host: dict[str, Counter] = defaultdict(Counter)
    messages: Counter = Counter()
    ci: Counter = Counter()
    ci_by_service: dict[str, Counter] = defaultdict(Counter)
    readme_v: Counter = Counter()
    year_v: dict[str, Counter] = defaultdict(Counter)
    broken_share: list[float] = []
    sampled = [r for r in probe.get("sampled_repos", []) if r in repos]
    for repo in sampled:
        info = repos[repo]
        kinds = []
        for x in info["badges"]:
            res = results.get(x["url"])
            if res is None:
                continue
            k = verdict(res, static=bool(x.get("static")), service=x["service"])
            kinds.append(k)
            v[k] += 1
            by_service[x["service"]][k] += 1
            by_host[(urlsplit(x["url"]).hostname or "").lower()][k] += 1
            if k == "says-nothing":
                messages[(res.get("message") or "").split(":")[-1].strip().lower()[:40]] += 1
            is_build = x["service"] in BUILD_SERVICES or (x["service"] == "shields.io" and (x.get("upstream") or "").startswith(
                ("github/actions", "github/workflow", "travis", "circleci", "appveyor", "gitlab/pipeline", "azure-devops/build")))
            if is_build:
                state = ci_state(res) if k == "ok" else "broken badge"
                ci[state or "other"] += 1
                ci_by_service[x["service"]][state or "other"] += 1
        if not kinds:
            continue
        n_broken = sum(k in BROKEN for k in kinds)
        readme_v["READMEs"] += 1
        readme_v["with a broken badge"] += bool(n_broken)
        readme_v["with half or more broken"] += n_broken / len(kinds) >= 0.5
        readme_v["with every badge broken"] += n_broken == len(kinds)
        broken_share.append(n_broken / len(kinds))
        band = "2022 or earlier" if info["year"] and info["year"] <= "2022" else ("2023 to 2025" if info["year"] <= "2025" else "2026")
        year_v[band]["READMEs"] += 1
        year_v[band]["with a broken badge"] += bool(n_broken)
        year_v[band]["badges"] += len(kinds)
        year_v[band]["broken badges"] += n_broken

    total = sum(v.values())
    broken = sum(v[k] for k in BROKEN)
    services = []
    for s, k in sorted(by_service.items(), key=lambda x: -sum(x[1].values())):
        n = sum(k.values())
        services.append({"service": s, "requested": n, "broken": sum(k[b] for b in BROKEN), "broken_pct": pct(sum(k[b] for b in BROKEN), n),
                         **{b: k[b] for b in BROKEN if k[b]}})
    dead_hosts = sorted(((sum(k.values()), h, pct(sum(k[b] for b in BROKEN), sum(k.values()))) for h, k in by_host.items()
                         if sum(k.values()) >= 10 and sum(k[b] for b in BROKEN) / sum(k.values()) >= 0.9), reverse=True)
    counts = sorted(per_readme)
    s = {"census": {
            "repositories_asked": c["repositories asked"], "gone_or_unreadable": c["repository gone or unreadable"],
            "no_readme_found": c["no README found"], "readmes": c["READMEs"],
            "readmes_with_a_badge": c["READMEs with a badge"], "readmes_with_a_badge_pct": pct(c["READMEs with a badge"], c["READMEs"]),
            "badges": c["badges"],
            "badges_per_readme": {"median": statistics.median(counts) if counts else 0, "p90": counts[int(len(counts) * 0.9)] if counts else 0,
                                  "max": counts[-1] if counts else 0},
            "readmes_with_more_than_50_badges": c["READMEs with more than 50 badges"],
            "services_by_readmes": service_readmes.most_common(30), "services_by_badges": service_badges.most_common(30),
            "distinct_services": len(service_badges),
            "shields": {"live": c["shields live badges"], "fixed_pictures": c["shields fixed pictures"],
                        "fixed_pictures_stating_a_live_fact": c["shields fixed pictures that state a live fact"],
                        "readmes_with_one": c["READMEs with a fixed picture that states a live fact"],
                        "live_by_source": upstream.most_common(20)},
            "by_year_of_last_push": {y: dict(k) for y, k in sorted(by_year.items()) if y}},
         "requested": {
            "readmes_sampled": readme_v["READMEs"], "of_readmes_with_1_to_50_badges": probe.get("eligible"),
            "badges": total, "distinct_urls": len(results),
            "verdicts": dict(v.most_common()), "broken": broken, "broken_pct": pct(broken, total),
            "readmes_with_a_broken_badge": readme_v["with a broken badge"],
            "readmes_with_a_broken_badge_pct": pct(readme_v["with a broken badge"], readme_v["READMEs"]),
            "readmes_with_half_or_more_broken": readme_v["with half or more broken"],
            "readmes_with_every_badge_broken": readme_v["with every badge broken"],
            "by_year_of_last_push": {y: {**dict(k), "with_a_broken_badge_pct": pct(k["with a broken badge"], k["READMEs"]),
                                         "broken_badges_pct": pct(k["broken badges"], k["badges"])} for y, k in year_v.items()},
            "by_service": services[:40],
            "hosts_where_9_in_10_fail": [{"host": h, "requested": n, "broken_pct": p} for n, h, p in dead_hosts],
            "what_the_empty_badges_say": messages.most_common(15),
            "build_badges": {"total": sum(ci.values()), "states": dict(ci.most_common()),
                             "by_service": {s: dict(k) for s, k in ci_by_service.items()}}}}
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_text(json.dumps(s, indent=1))
    print(json.dumps(s, indent=1)[:6000])


if __name__ == "__main__":
    main(*sys.argv[1:4])
