"""Turn what came back for a badge image into one of a few plain verdicts."""

from __future__ import annotations

import re

# Words a badge shows when the service behind it has nothing to say about this project any more.
NOTHING = re.compile(
    r"\b(unknown|invalid|not found|inaccessible|no longer available|unresponsive|unavailable|retired|not supported|"
    r"no longer supported|failed to|bad request|resource not accessible|move to|shut ?down|discontinued|"
    r"sunset|404|410|error)\b|github\.com/badges/shields/issues", re.I)
CI_STATE = re.compile(r"\b(passing|passed|success|succeeded|failing|failed|failure|errored|cancell?ed|no status|pending|running)\b", re.I)


TRANSIENT = re.compile(r"rate limit|\b(429|403|502|503|504)\b|timeout|unresponsive", re.I)


def verdict(result: dict, static: bool = False, service: str | None = None) -> str:
    """ok | unreachable | gone | not-an-image | says-nothing | unclear

    unreachable   the host does not answer (no DNS record, refused, TLS failure, timeout)
    gone          the host answers 404 or 410
    not-an-image  a web page came back where a picture should be (usually a redirect to a shutdown notice)
    says-nothing  a badge is drawn, but it reads "unknown", "not found", "invalid", "retired" and the like
    unclear       we cannot tell: the host refused our request (401, 403, 429), had a server error, or the badge
                  reports that its own source is rate limited. Never counted as broken.
    """
    if result.get("status") is None:
        return "unclear" if result.get("error") == "timeout" else "unreachable"
    status = result["status"]
    if status in (404, 410):
        return "gone"
    if status >= 400:
        return "unclear"
    ctype = result.get("type") or ""
    if ctype.startswith(("text/html", "application/json", "text/plain")) and not result.get("message"):
        # a repository file addressed through its web page may still be shown by the site that renders the README
        return "unclear" if service == "file in a repository" else "not-an-image"
    message = result.get("message") or ""
    if not static and message:
        if TRANSIENT.search(message):
            return "unclear"
        if NOTHING.search(message):
            return "says-nothing"
    return "ok"


def ci_state(result: dict) -> str | None:
    """For a build badge that works: what it reports (passing, failing, no status)."""
    m = CI_STATE.search(result.get("message") or "")
    if not m:
        return None
    word = m.group(1).lower()
    if word in ("passing", "passed", "success", "succeeded"):
        return "passing"
    if word in ("failing", "failed", "failure", "errored"):
        return "failing"
    return "no status" if word == "no status" else "other"
