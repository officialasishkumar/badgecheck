"""Find the badges in a README (Markdown, reStructuredText or HTML) and say which service each belongs to."""

from __future__ import annotations

import re
from urllib.parse import parse_qs, unquote, urlsplit

MD_IMAGE = re.compile(r"!\[(?P<alt>[^\]]*)\]\(\s*<?(?P<url>[^)\s]+?)>?(?:\s+[\"'][^\"']*[\"'])?\s*\)")
MD_REF_IMAGE = re.compile(r"!\[(?P<alt>[^\]]*)\]\s*\[(?P<ref>[^\]]*)\]")
MD_REF_DEF = re.compile(r"^\s{0,3}\[(?P<ref>[^\]]+)\]:\s*<?(?P<url>\S+?)>?(?:\s+[\"'(].*)?$", re.M)
HTML_IMG = re.compile(r"<img\b[^>]*?\bsrc\s*=\s*[\"']?(?P<url>[^\"'\s>]+)", re.I)
RST_IMAGE = re.compile(r"^\s*\.\.\s+(?:\|[^|]+\|\s+)?image::\s*(?P<url>\S+)", re.M)
ADOC_IMAGE = re.compile(r"\bimage::?(?P<url>https?://[^\[\s]+)\[")
ADOC_ATTR = re.compile(r"^:(?P<name>[\w-]+):\s+(?P<url>https?://\S+)\s*$", re.M)
ADOC_ATTR_IMAGE = re.compile(r"\bimage::?\{(?P<name>[\w-]+)\}\[")

# host (or host suffix) -> service name. Order matters for suffix matches.
HOSTS = [
    ("img.shields.io", "shields.io"), ("shields.io", "shields.io"), ("badgen.net", "badgen"),
    ("travis-ci.org", "Travis CI (.org)"), ("travis-ci.com", "Travis CI (.com)"),
    ("circleci.com", "CircleCI"), ("ci.appveyor.com", "AppVeyor"), ("codecov.io", "Codecov"),
    ("coveralls.io", "Coveralls"), ("badge.fury.io", "Fury"), ("badges.gitter.im", "Gitter"),
    ("david-dm.org", "David"), ("snyk.io", "Snyk"), ("codeclimate.com", "Code Climate"),
    ("api.codacy.com", "Codacy"), ("app.codacy.com", "Codacy"), ("goreportcard.com", "Go Report Card"),
    ("godoc.org", "GoDoc"), ("pkg.go.dev", "pkg.go.dev"), ("readthedocs.org", "Read the Docs"),
    ("readthedocs.io", "Read the Docs"), ("api.netlify.com", "Netlify"), ("sonarcloud.io", "SonarCloud"),
    ("scrutinizer-ci.com", "Scrutinizer"), ("lgtm.com", "LGTM"), ("bestpractices.coreinfrastructure.org", "OpenSSF Best Practices"),
    ("bestpractices.dev", "OpenSSF Best Practices"), ("api.securityscorecards.dev", "OpenSSF Scorecard"),
    ("api.scorecard.dev", "OpenSSF Scorecard"), ("zenodo.org", "Zenodo"), ("mybinder.org", "Binder"),
    ("colab.research.google.com", "Colab"), ("opencollective.com", "Open Collective"),
    ("dev.azure.com", "Azure Pipelines"), ("visualstudio.com", "Azure Pipelines"),
    ("poser.pugx.org", "Packagist (pugx)"), ("jitpack.io", "JitPack"), ("maven-badges.herokuapp.com", "Maven badges (Heroku)"),
    ("maven-badges.sml.io", "Maven badges"), ("javadoc.io", "javadoc.io"), ("anaconda.org", "Anaconda"),
    ("pepy.tech", "PePy"), ("pypip.in", "pypip.in"), ("forthebadge.com", "For the Badge"),
    ("awesome.re", "Awesome"), ("api.dependabot.com", "Dependabot badges"), ("badges.greenkeeper.io", "Greenkeeper"),
    ("img.badgesize.io", "Badgesize"), ("inch-ci.org", "Inch CI"), ("gemnasium.com", "Gemnasium"),
    ("waffle.io", "Waffle"), ("nodei.co", "NodeICO"), ("bettercodehub.com", "Better Code Hub"),
    ("requires.io", "requires.io"), ("landscape.io", "Landscape"), ("api.bintray.com", "Bintray"),
    ("bintray.com", "Bintray"), ("semaphoreci.com", "Semaphore"), ("app.wercker.com", "Wercker"),
    ("cloud.drone.io", "Drone"), ("api.cirrus-ci.com", "Cirrus CI"), ("gitlab.com", "GitLab"),
    ("github.com", "GitHub Actions"), ("raw.githubusercontent.com", "file in a repository"),
    ("hits.seeyoufarm.com", "hit counter"), ("komarev.com", "hit counter"), ("visitor-badge.laobi.icu", "hit counter"),
    ("api.star-history.com", "Star History"), ("deepsource.io", "DeepSource"), ("deepsource.com", "DeepSource"),
    ("app.fossa.com", "FOSSA"), ("app.fossa.io", "FOSSA"), ("api.reuse.software", "REUSE"),
    ("discordapp.com", "Discord"), ("discord.com", "Discord"), ("gitpod.io", "Gitpod"),
    ("app.bitrise.io", "Bitrise"), ("build.appcenter.ms", "App Center"), ("badge.buildkite.com", "Buildkite"),
    ("ci.testling.com", "Testling"), ("saucelabs.com", "Sauce Labs"), ("app.saucelabs.com", "Sauce Labs"),
    ("isitmaintained.com", "Is It Maintained"), ("badges.frapsoft.com", "frapsoft"), ("cdn.rawgit.com", "RawGit"),
    ("rawgit.com", "RawGit"), ("api.codeclimate.com", "Code Climate"), ("hosted.weblate.org", "Weblate"),
    ("crowdin.com", "Crowdin"), ("badges.crowdin.net", "Crowdin"), ("www.codefactor.io", "CodeFactor"),
    ("codefactor.io", "CodeFactor"), ("api.codiga.io", "Codiga"), ("wakatime.com", "WakaTime"),
    ("trendshift.io", "Trendshift"), ("dcbadge.limes.pink", "Discord"), ("dcbadge.vercel.app", "Discord"),
    ("insights.linuxfoundation.org", "LFX Insights"), ("api.hellogithub.com", "HelloGitHub"),
    ("api.producthunt.com", "Product Hunt"), ("repology.org", "Repology"), ("docs.rs", "docs.rs"),
    ("packagephobia.com", "Package Phobia"), ("scan.coverity.com", "Coverity"), ("deepwiki.com", "DeepWiki"),
    ("glama.ai", "Glama"), ("data.jsdelivr.com", "jsDelivr"), ("www.codetriage.com", "CodeTriage"),
    ("github-readme-stats.vercel.app", "readme stats card"), ("www.herokucdn.com", "Deploy button"),
    ("vercel.com", "Deploy button"), ("deploy.cloud.run", "Deploy button"), ("www.netlify.com", "Deploy button"),
]
BADGE_WORDS = re.compile(r"badge|shield|/status(\.svg|\.png|$|\?)|\.svg\?(branch|style|label)=|build_status|buildstatus", re.I)
SHIELDS_STATIC = re.compile(r"^/(?:static/v1|badge/)")


def service_of(url: str) -> str | None:
    """The badge service behind an image URL, or None when the image does not look like a badge."""
    try:
        parts = urlsplit(url if "://" in url else "https://" + url.lstrip("/"))
    except ValueError:
        return None
    host = (parts.hostname or "").lower()
    if not host:
        return None
    path = parts.path or "/"
    for suffix, name in HOSTS:
        if host == suffix or host.endswith("." + suffix):
            if name == "GitHub Actions":
                if re.search(r"/(workflows|actions/workflows)/.+/badge\.svg$", path):
                    return name
                return "file in a repository" if BADGE_WORDS.search(path) else None
            if name == "file in a repository":
                return name if BADGE_WORDS.search(path) else None
            if name in ("GitLab", "Codecov", "CircleCI", "Snyk", "Open Collective", "Zenodo", "Discord", "Azure Pipelines",
                        "Anaconda", "Read the Docs", "pkg.go.dev", "Gitpod", "Crowdin", "Weblate", "Colab", "Binder",
                        "JitPack", "PePy", "Netlify", "DeepSource", "FOSSA", "WakaTime", "Sauce Labs", "Deploy button",
                        "Travis CI (.com)", "Travis CI (.org)", "Semaphore", "Code Climate", "javadoc.io"):
                looks = BADGE_WORDS.search(url) or path.endswith((".svg", ".png")) or "/widget" in path
                if name == "Open Collective":             # sponsor avatars and contributor walls are not badges
                    looks = path.endswith("/badge.svg")
                return name if looks else None
            return name
    if host.startswith(("shields.", "badge.", "badges.")):
        return "other host"                           # a self-hosted badge server
    return "other host" if BADGE_WORDS.search(path) and (path.endswith((".svg", ".png")) or "/badge" in path) else None


LIVE_LABELS = {"build", "builds", "test", "tests", "unit tests", "ci", "coverage", "code coverage", "cov", "lint", "pipeline",
               "checks", "e2e", "docs build", "build status", "test coverage"}
LIVE_MESSAGES = {"passing", "passed", "failing", "failed", "success", "successful"}


def static_parts(url: str) -> tuple[str, str]:
    """(label, message) of a fixed shields.io picture."""
    parts = urlsplit(url)
    path = unquote(parts.path)
    if path.startswith("/static/v1"):
        q = {k: v[0] for k, v in parse_qs(parts.query).items()}
        return q.get("label", ""), q.get("message", "")
    body = re.sub(r"\.(svg|png|json)$", "", path[len("/badge/"):])
    pieces = [p.replace("\0", "-").replace("_", " ").strip() for p in body.replace("--", "\0").split("-")]
    if len(pieces) >= 3:
        return pieces[0], "-".join(pieces[1:-1])
    return ("", pieces[0]) if len(pieces) == 2 else ("", "")


def shields_kind(url: str) -> dict:
    """For a shields.io URL: is it a fixed picture, and which upstream service does it ask?"""
    parts = urlsplit(url)
    path = unquote(parts.path)
    if SHIELDS_STATIC.match(path):
        label, message = static_parts(url)
        live = label.lower() in LIVE_LABELS or message.lower() in LIVE_MESSAGES
        return {"static": True, "upstream": None, "claims_a_live_fact": live}
    seg = [s for s in path.split("/") if s]
    upstream = "/".join(seg[:2]) if seg and seg[0] in ("github", "gitlab", "bitbucket") and len(seg) > 1 else (seg[0] if seg else None)
    return {"static": False, "upstream": upstream, "claims_a_live_fact": False}


def clean(url: str) -> str:
    return url.strip().strip("<>").replace("&amp;", "&")


def badges(text: str) -> list[dict]:
    """Every badge image in a README, in order. A URL repeated in the file is reported once."""
    refs = {m.group("ref").strip().lower(): clean(m.group("url")) for m in MD_REF_DEF.finditer(text)}
    found: list[tuple[int, str]] = []
    for m in MD_IMAGE.finditer(text):
        found.append((m.start(), clean(m.group("url"))))
    for m in MD_REF_IMAGE.finditer(text):
        ref = (m.group("ref") or m.group("alt")).strip().lower()
        if ref in refs:
            found.append((m.start(), refs[ref]))
    for m in HTML_IMG.finditer(text):
        found.append((m.start(), clean(m.group("url"))))
    for m in RST_IMAGE.finditer(text):
        found.append((m.start(), clean(m.group("url"))))
    for m in ADOC_IMAGE.finditer(text):
        found.append((m.start(), clean(m.group("url"))))
    attrs = {m.group("name"): clean(m.group("url")) for m in ADOC_ATTR.finditer(text)}
    for m in ADOC_ATTR_IMAGE.finditer(text):
        if m.group("name") in attrs:
            found.append((m.start(), attrs[m.group("name")]))
    out, seen = [], set()
    for _, url in sorted(found):
        if not url.lower().startswith(("http://", "https://", "//")) or url in seen:
            continue
        if url.startswith("//"):
            url = "https:" + url
        service = service_of(url)
        if not service:
            continue
        seen.add(url)
        row = {"url": url, "service": service}
        if service == "shields.io":
            row.update(shields_kind(url))
        out.append(row)
    return out
