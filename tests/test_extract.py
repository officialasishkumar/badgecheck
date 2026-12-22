from badgecheck.extract import badges, service_of, shields_kind

README = """
# Project

[![Build Status](https://travis-ci.org/o/r.svg?branch=master)](https://travis-ci.org/o/r)
[![CI](https://github.com/o/r/actions/workflows/ci.yml/badge.svg)](https://github.com/o/r/actions)
[![npm](https://img.shields.io/npm/v/pkg.svg)](https://www.npmjs.com/package/pkg)
![coverage](https://img.shields.io/badge/coverage-100%25-brightgreen)
[![Go Report][report-badge]][report]
<a href="https://codecov.io/gh/o/r"><img src="https://codecov.io/gh/o/r/branch/main/graph/badge.svg" alt="cov"></a>

![screenshot](https://raw.githubusercontent.com/o/r/main/docs/screenshot.png)
![logo](docs/logo.svg)
![again](https://img.shields.io/npm/v/pkg.svg)

[report-badge]: https://goreportcard.com/badge/github.com/o/r
[report]: https://goreportcard.com/report/github.com/o/r
"""


def test_badges_are_found_in_every_syntax():
    found = badges(README)
    assert [b["service"] for b in found] == ["Travis CI (.org)", "GitHub Actions", "shields.io", "shields.io",
                                              "Go Report Card", "Codecov"]
    assert len({b["url"] for b in found}) == 6            # the repeated npm badge is reported once


def test_screenshots_and_local_images_are_not_badges():
    urls = [b["url"] for b in badges(README)]
    assert not any("screenshot" in u or "logo" in u for u in urls)
    assert service_of("https://raw.githubusercontent.com/o/r/main/docs/screenshot.png") is None
    assert service_of("https://github.com/o/r/blob/main/demo.gif") is None
    assert service_of("https://user-images.githubusercontent.com/1/abc.png") is None


def test_service_of():
    assert service_of("https://img.shields.io/pypi/v/x") == "shields.io"
    assert service_of("https://github.com/o/r/workflows/CI/badge.svg") == "GitHub Actions"
    assert service_of("https://ci.appveyor.com/api/projects/status/abc?svg=true") == "AppVeyor"
    assert service_of("https://badges.gitter.im/o/r.svg") == "Gitter"
    assert service_of("https://david-dm.org/o/r.svg") == "David"
    assert service_of("https://api.travis-ci.com/o/r.svg?branch=main") == "Travis CI (.com)"
    assert service_of("https://example.com/assets/build-badge.svg") == "other host"
    assert service_of("https://raw.githubusercontent.com/o/r/main/.github/badges/coverage.svg") == "file in a repository"
    assert service_of("https://codecov.io/gh/o/r") is None
    assert service_of("not a url") is None


def test_shields_static_and_dynamic():
    s = shields_kind("https://img.shields.io/badge/coverage-100%25-brightgreen")
    assert s == {"static": True, "upstream": None, "claims_a_live_fact": True}
    assert shields_kind("https://img.shields.io/badge/license-MIT-blue.svg")["claims_a_live_fact"] is False
    assert shields_kind("https://img.shields.io/badge/build-passing-green")["claims_a_live_fact"] is True
    assert shields_kind("https://img.shields.io/travis/o/r.svg") == {"static": False, "upstream": "travis", "claims_a_live_fact": False}
    assert shields_kind("https://img.shields.io/github/workflow/status/o/r/CI")["upstream"] == "github/workflow"
    assert shields_kind("https://img.shields.io/static/v1?label=tests&message=passing&color=green")["claims_a_live_fact"] is True
    # a status label the author chose is an opinion, not a live fact
    assert shields_kind("https://img.shields.io/badge/status-active-success.svg")["claims_a_live_fact"] is False
    assert shields_kind("https://img.shields.io/badge/status-beta-orange")["claims_a_live_fact"] is False
    assert shields_kind("https://img.shields.io/badge/docs-passing-green.svg")["claims_a_live_fact"] is True
    assert shields_kind("https://img.shields.io/badge/code_coverage-87%25-green")["claims_a_live_fact"] is True
    assert shields_kind("https://img.shields.io/badge/made--with-love-red")["claims_a_live_fact"] is False


def test_rst_and_html():
    rst = """
.. image:: https://readthedocs.org/projects/x/badge/?version=latest
   :target: https://x.readthedocs.io

.. |pypi| image:: https://badge.fury.io/py/x.svg
"""
    assert [b["service"] for b in badges(rst)] == ["Read the Docs", "Fury"]
    html = '<p><img alt="x" src=https://img.shields.io/github/stars/o/r height="20"></p>'
    assert badges(html)[0]["url"] == "https://img.shields.io/github/stars/o/r"


def test_sponsor_avatars_are_not_badges_and_new_hosts():
    assert service_of("https://opencollective.com/x/sponsor/0/avatar.svg") is None
    assert service_of("https://opencollective.com/x/contributors.svg?width=890") is None
    assert service_of("https://opencollective.com/x/backers/badge.svg") == "Open Collective"
    assert service_of("https://trendshift.io/api/badge/repositories/123") == "Trendshift"
    assert service_of("https://shields.example.org/badge/a-b-blue.svg") == "other host"
    assert service_of("https://flathub.org/api/badge?svg&locale=en") == "other host"


def test_odd_characters_and_asciidoc():
    md = "![Python >= 3.10](https://img.shields.io/badge/python->=3.10-red.svg) ![g](https://img.shields.io/badge/Tom's_Guide-E1261C)"
    assert [b["url"] for b in badges(md)] == ["https://img.shields.io/badge/python->=3.10-red.svg",
                                             "https://img.shields.io/badge/Tom's_Guide-E1261C"]
    adoc = """
:ci_badge: https://github.com/o/r/actions/workflows/ci.yml/badge.svg
image:{ci_badge}[CI]
image::https://img.shields.io/maven-central/v/g/a.svg[Maven]
"""
    assert [b["service"] for b in badges(adoc)] == ["GitHub Actions", "shields.io"]
    assert badges("![x](<https://img.shields.io/npm/v/a>)")[0]["url"] == "https://img.shields.io/npm/v/a"
