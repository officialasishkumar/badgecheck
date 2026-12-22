# Talk: Write the Docs Portland 2027 (2-4 May 2027; 30 minutes + Q&A)

Speakers: Asish Kumar, Akash Kumar. Not presented anywhere else. Submitted 22 December 2026 (pretalx, state: submitted; in-person talk).

The call prefers one speaker and asks for a reason when there are two; the reason is given under "Other information".

## Title

Build: Unknown. What the Badges on 50,000 READMEs Still Tell Readers

## Abstract (100-300 words, published in the schedule)

The badges at the top of a README are the shortest documentation a project has. One picture each says that the build passes, that this is the current version, that the docs exist. They are also the documentation nobody rereads: you add them on day one and never look at them again.

We wanted to know how well that first line of documentation ages. We read the READMEs of the 50,000 most-starred repositories on GitHub and found badges in three of every five, about 200,000 badges in all. Then we asked for every badge in a random sample of 8,000 of those READMEs and wrote down what came back.

Most badges still work. But nearly one README in five shows at least one badge that no longer says anything: a grey "unknown", a broken image, or a notice that the service has shut down. In repositories that have been quiet since 2022 it is one in two. And the cause is rarely neglect of a single badge. A service retires, and every README that trusted it changes overnight without a single commit.

In this talk we share what the data says about which badges age well, and a small routine for keeping the top of a README honest.

You will take away:

- A way to think about badges as documentation with a shelf life
- Which kinds of badge keep working for years, and which depend on someone else staying in business
- A five-minute review you can add to your docs maintenance checklist

## Who is this talk for?

Anyone who owns a README or a docs landing page: technical writers who maintain a project's front page, developers who add badges without thinking about them again, support staff and community contributors who use the badge row to judge whether a project is alive. No knowledge of build or packaging tools is needed; each kind of badge is explained with one picture.

## Why is this helpful, applicable, important?

Specifics for the committee (spoilers):

- The numbers. 61% of 49,474 READMEs carry badges, a median of 4. In a random sample of 8,000 READMEs we requested 37,890 badges once each: 5% of badges and 18% of READMEs are affected, and in 7% of READMEs half or more of the badges are dead. By last activity of the repository: 50% (2022 or earlier), 32% (2023 to 2025), 11% (2026).
- The main finding: badges die in groups, not one by one. 89% of the badges that still point at travis-ci.org are dead, and 2,258 of the 50,000 READMEs still carry one. For four other services that closed or retired their badges it is 100%. Badges that read from a package registry almost never die (under 1%), and the repository host's own build badges fail in 3% of cases.
- A second finding: 37% of shields.io badges are fixed pictures whose text the author typed. A small number state live facts such as "build: passing" that nothing checks.
- What build badges say when they do work: 56% passing, 11% failing, 12% "no status".
- Method and limits, shown honestly: one request per badge, a second request to confirm (322 of 326 verdicts unchanged), and what we did not measure (whether a working badge is correct).
- The routine we propose, as process rather than tooling: review the badge row when a service announces a shutdown; prefer badges whose source is something the project already depends on; make every badge link to the thing it claims; do not present an opinion as a status; and put the top of the README in the same review cycle as the rest of the docs.

This is a talk about documentation maintenance and trust signals, backed by data. The small open source checker we wrote to collect the data appears on one slide; the talk does not depend on it.

## Other information

We prepare and present our talks together, which is why this proposal has two speakers.

Asish Kumar is a backend engineer in Hyderabad, India, with more than 900 merged pull requests across 130+ open source projects, among them Prometheus, Backstage, Keycloak and CPython. He was a Google Summer of Code contributor in 2024 and 2025 and an LFX mentee in 2024, and has an accepted talk at the openSUSE Open Developers Summit in Barcelona in February 2027. Every one of those contributions started by reading someone's README.

The data, code and method for this talk are public (MIT): https://github.com/officialasishkumar/badgecheck (results/RESULTS.md).

## Outline (30 minutes)

1. The smallest documentation a project has, and why nobody rereads it (3 min)
2. What we read and how we counted: 50,000 READMEs, 203,012 badges, 88 services (4 min)
3. What comes back: works, "unknown", gone, a shutdown notice; one README in five (5 min)
4. Badges die in groups: Travis CI and four other services (5 min)
5. Fixed pictures and badges that state opinions as facts (3 min)
6. What build badges say when they work (2 min)
7. A routine for the top of the README, and what the data cannot tell us (6 min)
8. Close (2 min)

## Numbers

See results/RESULTS.md (22 December 2026). No repository is named.
