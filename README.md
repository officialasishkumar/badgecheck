# badgecheck

Do the badges in this README still say something?

The row of badges at the top of a README is the shortest documentation a project has: the build passes, this is
the current version, the docs exist. Nobody reads them again after adding them. `badgecheck` requests each badge
once and tells you which ones no longer report anything.

```console
$ badgecheck README.md
ok            shields.io         npm: v5.3.0
says-nothing  Travis CI (.org)   build: unknown
              https://travis-ci.org/o/r.svg?branch=master   (redirects to api.travis-ci.com)
unreachable   David              the host does not answer
              https://david-dm.org/o/r.svg
gone          GitHub Actions     the host answers 404 or 410
              https://github.com/o/r/workflows/CI/badge.svg
ok            shields.io         build: passing
              https://img.shields.io/badge/build-passing-green   (a fixed picture: it will say this whatever
              happens to the project)

5 badge(s), 3 no longer say anything, 1 fixed picture(s) stating a live fact
```

| Verdict | Meaning |
|---|---|
| `ok` | a picture comes back and reports something |
| `says-nothing` | a badge is drawn, but it reads "unknown", "not found", "invalid", "retired" and the like |
| `gone` | the address answers 404 or 410 |
| `unreachable` | the host does not answer at all |
| `not-an-image` | a web page comes back where the picture should be, usually a shutdown notice |
| `unclear` | cannot tell: the host refused the request or is rate limited. Never counted as broken |

Exit status: 0 every badge answers, 1 at least one does not, 2 the file could not be read. `--json` prints the
same as JSON. `--offline` lists the badges without requesting them.

## Install

```console
pip install git+https://github.com/officialasishkumar/badgecheck
badgecheck README.md
```

## What we measured (22 December 2026)

Full numbers and method: [results/RESULTS.md](results/RESULTS.md).

We read the README of each of the 50,000 most-starred repositories on GitHub and requested every badge in a
random sample of 8,000 of them.

- 61% of READMEs carry at least one badge: 203,012 badges in 30,094 READMEs, a median of 4 each.
- **18% of READMEs with badges show at least one that no longer says anything.** In 7% half or more of the
  badges are like that, in 3% all of them.
- Per badge the number is small, 5%. The damage is concentrated: a README is either tended or it is not.
- Age decides. Where the repository was last pushed in 2022 or earlier, 50% of READMEs have a dead badge; where
  it was pushed in 2026, 11%.
- Most dead badges did not break one by one. A service went away and took every badge with it: 89% of the
  badges still pointing at travis-ci.org are dead, and all of those for Go Report Card, David, Bintray and the
  old Code Climate addresses.
- 37% of shields.io badges are fixed pictures. 218 of them state a live fact such as "build: passing".
- Of 5,075 build badges, 56% say passing, 11% failing, 12% "no status", and 17% do not work.

## Reproduce

```console
python -m badgecheck.readmes_raw REPOS.json results/raw/readmes.jsonl
python -m badgecheck.probe results/raw/readmes.jsonl results/raw/probe.json 8000
python -m badgecheck.analyze results/raw/readmes.jsonl results/raw/probe.json results
```

`REPOS.json` is a list of `{"repo": "owner/name", "stars": n, "pushed_at": "..."}`. The downloaded READMEs and
the per-address answers stay in `results/raw/`, which is not part of this repository. The summary holds counts
only and names no repository.

## Tests

```console
pip install -e . pytest && pytest
```

MIT licensed.
