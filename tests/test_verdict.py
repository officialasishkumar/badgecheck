from badgecheck.probe import svg_message
from badgecheck.verdict import ci_state, verdict


def r(status=200, ctype="image/svg+xml", message=None, error=None):
    return {"status": status, "type": ctype, "message": message, "error": error}


def test_verdicts():
    assert verdict(r(message="npm: v5.3.0")) == "ok"
    assert verdict(r(message="build: failing")) == "ok"                  # a red badge still tells the truth
    assert verdict(r(message="build: unknown")) == "says-nothing"
    assert verdict(r(message="404: badge not found")) == "says-nothing"
    assert verdict(r(message="dependencies: inaccessible")) == "says-nothing"
    assert verdict(r(message="Greenkeeper: Move to Snyk")) == "says-nothing"
    assert verdict(r(message="githubworkflowstatus: https://github.com/badges/shields/issues/8671")) == "says-nothing"
    assert verdict(r(status=404, ctype="text/html")) == "gone"
    assert verdict(r(status=410)) == "gone"
    assert verdict(r(ctype="text/html")) == "not-an-image"
    assert verdict(r(message="go report: retired")) == "says-nothing"
    # refusals, server errors and rate limits tell us nothing about the badge
    assert verdict(r(status=403, ctype="text/html")) == "unclear"
    assert verdict(r(status=429)) == "unclear"
    assert verdict(r(status=502)) == "unclear"
    assert verdict(r(message="downloads: rate limited by upstream service")) == "unclear"
    assert verdict(r(message="bundlephobia: 429")) == "unclear"
    assert verdict(r(ctype="text/html"), service="file in a repository") == "unclear"
    assert verdict({"status": None, "error": "dns"}) == "unreachable"
    assert verdict({"status": None, "error": "timeout"}) == "unclear"
    assert verdict(r(ctype="image/png")) == "ok"


def test_a_fixed_picture_is_never_judged_by_its_words():
    assert verdict(r(message="status: deprecated"), static=True) == "ok"
    assert verdict(r(message="status: unknown"), static=True) == "ok"


def test_ci_state():
    assert ci_state(r(message="ci - passing")) == "passing"
    assert ci_state(r(message="build: failing")) == "failing"
    assert ci_state(r(message="Tests - no status")) == "no status"
    assert ci_state(r(message="npm: v1.0.0")) is None


def test_svg_message():
    shields = '<svg aria-label="build: passing"><title>build: passing</title><text>build</text><text>build</text><text>passing</text></svg>'
    assert svg_message(shields) == "build: passing"
    plain = '<svg><text x="1">coverage</text><text x="1">coverage</text><text>91%</text><text>91%</text></svg>'
    assert svg_message(plain) == "coverage: 91%"
    assert svg_message("<svg></svg>") is None
