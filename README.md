Supply chain risk prototype

This is a small prototype for the OpenSSF BEAR mentorship project.

The question I wanted to answer is simple. When a project has a good OpenSSF Scorecard score, does it still depend on packages that have a low score or known bugs?

I also took a first look at a second question. Which packages are used by many projects at once, so that one weak package could affect all of them?

I collected the data on 10 December 2026 for 5 Python projects.

What I did

I picked 5 Python projects. Two are libraries, requests and flask. Three are apps, poetry, mitmproxy and warehouse.

I downloaded each project and looked for its lockfile. A lockfile lists the exact version of every package a project uses. requests does not have one, so I could not check its dependencies.

A lockfile also lists tools that maintainers use only for testing. Users never get these, so I removed them and kept only the packages a user really installs. Before this step flask showed 66 known bugs. After it, flask showed 1.

I made an SBOM for each project with Syft. Then I checked every package and version against the OSV database with osv-scanner. One bug can have several IDs, and osv-scanner counts it once.

For every package I found its GitHub repo from the links on its PyPI page. Then I got the Scorecard score of every repo from the public Scorecard API. No token is needed for this.

Finally I joined everything into one table and counted the results.

Results

I called a dependency weak if its Scorecard score is below 5. I also tried a stricter line of 4 to see if the picture changes. I called a project good if its own score is 6 or more. That makes requests, flask and mitmproxy good, but requests has no dependency data.

requests has a score of 7.7. It has no lockfile, so there is no dependency data.

flask has a score of 7.1. It has 7 runtime dependencies. 1 has a known bug, 1 is weak, and 3 have no score.

mitmproxy has a score of 6.4. It has 45 runtime dependencies. 2 have known bugs, 10 are weak, 5 if I use the stricter line, and 13 have no score.

poetry has a score of 3.1. It has 53 runtime dependencies. 1 has known bugs, 14 are weak, 3 with the stricter line, and 13 have no score.

warehouse has no score. It has 182 runtime dependencies. 1 has known bugs, 38 are weak, 23 with the stricter line, and 45 have no score.

What I learned from this

The two projects with a good score, flask and mitmproxy, do depend on a few packages with known bugs or a low score. For example, flask uses werkzeug 3.1.8, which has one known bug.

A good score for a package does not mean the version in use is safe. filelock has a score of 8.7, but the version poetry uses has 30 known bugs.

A lot of data is missing. In each project, between 25 and 43 percent of the dependencies have no score. With only 5 projects this is a first look, not a final answer.

Question 1: which Scorecard checks are low most often

I also looked at the separate Scorecard checks for the 170 repos that have a score. I called a check low if it scores below 5. When a check returns minus 1, Scorecard could not decide, and I counted those apart.

The checks that are low most often are CII-Best-Practices (157 of 170 repos), Branch-Protection (84 of 101 with a result), SAST (118 of 163), Fuzzing (113 of 170), Pinned-Dependencies (104 of 161) and Code-Review (105 of 169). The checks that are almost never low are License, Binary-Artifacts and Dangerous-Workflow.

Some checks could not decide for many repos. Signed-Releases had a result for only 42 repos and Branch-Protection for 101. Four checks, CI-Tests, Dependency-Update-Tool, Vulnerabilities and Contributors, came back for only 11 or 12 repos, so I do not draw conclusions from them.

All these repos are Python packages, so this does not show whether the gaps differ between ecosystems. The full list is in results/checks_summary.txt.

Shared packages

click, jinja2 and werkzeug are used by 3 of the 4 projects that have data. click and jinja2 have no Scorecard score at all. The full list is in results/summary.txt.

Missing data

Wherever I could not find data I wrote missing. I never counted it as 0 or as safe.

requests has no lockfile. Libraries usually give only a range of versions, so the exact versions users get are not known.

16 of 244 packages have no GitHub link on PyPI. I opened 6 of them by hand. Some are on SourceForge or GitLab, some link only to a website, and one has no links at all.

48 of 218 repos have no Scorecard result. This includes warehouse itself and well known repos like pallets/click.

The Scorecard API knows some repos by their exact name and some only in small letters, so my script tries both.

Limits

I used only 5 well known Python projects. Less known projects may look very different.

A lockfile shows what the maintainers locked. It is not always what every user installs.

Syft finds requirements files by their file name. It skipped the warehouse file called main.txt until I copied it with the name requirements.txt.

Only known public bugs from OSV are counted. Finding no bugs does not mean there are none.

I used only the overall Scorecard score. Some scores have a date later than the day I collected the data. I kept what the API returned.

Some packages install only on certain systems, like colorama on Windows. I counted them like all the others.

When a shared package is used in different versions, I show the highest bug count among them.

Fair reporting

This work is not meant to blame any project or maintainer. Most of these packages are looked after by a few volunteers. The goal is to show which shared packages could use more help. I only used bugs that are already public in OSV. If I ever find a new bug, I will tell the maintainers privately first.

How to run

You need Python 3.11 or newer, git, Syft, osv-scanner and uv. The scripts use only the Python standard library.

First clone the 5 projects and make a list of runtime packages for each one in data/runtime. For flask and mitmproxy I used uv export, for poetry the main group in poetry.lock, and for warehouse requirements/main.txt. Then make the SBOMs with Syft and scan them with osv-scanner. Then run the four scripts in the scripts folder in this order: find_repos.py, get_scores.py, build_table.py, analyze.py, get_checks.py. The results go into the results folder.

The folders data/sbom and data/osv keep my first scan, from before I removed the testing tools. I kept them to show the difference.
