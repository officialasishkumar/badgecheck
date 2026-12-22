# Results: the badges in 50,000 READMEs

Collected and analysed 22 December 2026. Machine-readable numbers: [summary.json](summary.json).

## What was read

The README of each of the 50,000 most-starred repositories on GitHub (1,271 stars or more when listed on
19 December 2026), fetched as a plain file. 49,474 have a README under one of ten usual names; 526 do not.

A badge here is an image served by a badge service or by a build, coverage, package or hosting service for
embedding (88 services recognised), or any image whose address contains "badge" or "shield". Screenshots,
logos, sponsor avatars and statistics cards are not counted. Markdown, HTML, reStructuredText and AsciiDoc
image syntax are read.

## Census (all 49,474 READMEs)

- 30,094 READMEs (60.8%) carry at least one badge: 203,012 badges in total.
- Among READMEs with badges the median is 4 and nine in ten have 9 or fewer. 216 have more than 50; those
  are lists that show other projects' badges.
- Badges are getting more common: 69% of READMEs in repositories pushed in 2026 have one, against 33% where
  the last push was in 2018 or 2019.

READMEs using each service (a README can use several):

| Service | READMEs |
|---|---|
| shields.io | 22,784 |
| GitHub Actions | 8,877 |
| Travis CI, travis-ci.org addresses | 2,258 |
| Star History | 2,110 |
| Codecov | 1,907 |
| Fury (package versions) | 1,234 |
| Gitter | 1,091 |
| Coveralls | 884 |
| Go Report Card | 842 |
| Read the Docs | 740 |

shields.io draws 146,282 of the badges. 54,798 of those (37%) are fixed pictures whose text the author typed
(`/badge/license-MIT-blue`). 218 fixed pictures, in 193 READMEs, state something that changes: "build:
passing", "tests: passing", "coverage: 87%".

## What comes back when the badges are requested

8,000 READMEs were drawn at random from the 29,878 that have between 1 and 50 badges, and every badge in them
was requested once: 37,890 badges, 34,086 distinct addresses. Whole READMEs were sampled so that per-README
figures are unbiased. With 8,000 READMEs the main percentage is accurate to within 0.8 points (95%).

| Verdict | Badges | Share |
|---|---|---|
| a picture that reports something | 35,428 | 93.5% |
| drawn, but reads "unknown", "not found", "invalid", "retired" | 1,132 | 3.0% |
| the address answers 404 or 410 | 545 | 1.4% |
| the host does not answer | 216 | 0.6% |
| a web page instead of a picture | 27 | 0.1% |
| unclear: refused, server error or rate limited | 542 | 1.4% |

The first row is "works", the next four are "no longer says anything" (1,920 badges, 5.1%), and the last is
left out of both.

Per README:

| | READMEs | Share of the 8,000 |
|---|---|---|
| at least one badge that no longer says anything | 1,429 | 17.9% |
| half or more of its badges | 538 | 6.7% |
| every badge | 240 | 3.0% |

Scaled to all READMEs with 1 to 50 badges, about 5,300 of the 50,000 most-starred repositories show a dead
badge at the top of their README.

By when the repository was last pushed:

| Last push | READMEs | With a dead badge | Dead badges |
|---|---|---|---|
| 2022 or earlier | 568 | 50.2% | 24.6% |
| 2023 to 2025 | 1,573 | 32.0% | 12.0% |
| 2026 | 5,859 | 10.9% | 2.6% |

## Which badges die

Services with at least 40 badges requested and 5% or more dead:

| Service | Requested | Dead |
|---|---|---|
| Go Report Card | 235 | 100% (every badge reads "go report: retired") |
| David (dependency status) | 65 | 100% (the host does not answer) |
| Maven badges on Heroku | 55 | 100% |
| Travis CI, travis-ci.org addresses | 599 | 88.5% ("build: unknown", 404, or no answer) |
| Code Climate | 67 | 82.1% |
| Discord widgets | 73 | 27.4% |
| Codacy | 74 | 25.7% |
| Travis CI, travis-ci.com addresses | 70 | 22.9% |
| AppVeyor | 111 | 18.9% |
| SonarCloud | 136 | 5.9% |
| CircleCI | 127 | 5.5% |
| Codecov | 514 | 5.4% |
| Coveralls | 210 | 5.2% |

For comparison: shields.io 1.7% of 25,632, GitHub Actions 3.1% of 3,416 (the workflow file was renamed or
removed), and none dead among Fury (394), Gitter (254), PePy (200), Star History (559), OpenSSF Best Practices
(134) or pkg.go.dev (133).

Twelve hosts answered nothing useful for nine in ten requests or more: goreportcard.com, david-dm.org,
maven-badges.herokuapp.com, codeclimate.com, secure.travis-ci.org, api.travis-ci.org, api.bintray.com,
codebeat.co, dcbadge.vercel.app, visitor-badge.glitch.me, hits.seeyoufarm.com and badges.greenkeeper.io.

What the badges that draw but say nothing actually read: "unknown" (427), "retired" (235), "badge not found"
(166), "retired badge" (74), "invalid" (55), then "inaccessible", "repo not found", "Move to Snyk" and a link
to an issue about a removed shields.io route.

## What build badges say

5,075 of the requested badges are build status badges (GitHub Actions, Travis, CircleCI, AppVeyor and the
shields.io routes for them).

| State | Badges | Share |
|---|---|---|
| passing | 2,867 | 56.5% |
| the badge does not work | 851 | 16.8% |
| no status (the workflow has not run on that branch) | 585 | 11.5% |
| failing | 569 | 11.2% |
| something else (pending, cancelled, custom text) | 203 | 4.0% |

So the first thing a README says about its build is "passing" a little more than half the time.

## Checks on the method

- **Requested twice.** 60 random badges of each verdict (26 for the rarest) were requested again later. 322 of
  326 got the same verdict. All 206 dead ones stayed dead; the 4 that changed went from "unclear" to working.
- **The finder against a plain search.** Every `img.shields.io` address found by a plain text search over all
  READMEs was compared with what the badge finder extracted: it had 97.8% of them before the last fixes
  (unusual characters in addresses, AsciiDoc).
- **Pilot.** A pilot on 1,500 READMEs showed that some services refuse automated requests (403, 429) and that
  shields.io sometimes reports its own source as rate limited. Those answers were moved to "unclear" and are
  never counted as dead.

## Limits

- One request per badge, from one machine, on one day. A service that was down that hour counts against its
  badges; the second request above suggests this is rare.
- We ask the badge service directly. A README shown on GitHub loads images through GitHub's image proxy,
  which caches them, so a reader can see an older picture for a while.
- A badge that works can still be wrong. We did not check that a version badge shows the right version, only
  that it shows one. A fixed picture always "works".
- "Dead" does not mean nobody cares: some projects are finished and still useful. The numbers describe what a
  reader sees, not how well a project is kept.
- The 216 list-style READMEs with more than 50 badges are in the census but were not requested.
- The repositories are the most-starred ones. Less popular projects may look different.
