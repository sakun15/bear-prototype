import csv
from collections import defaultdict

rows = list(csv.DictReader(open("results/table.csv")))
lines = []

def say(text=""):
    print(text)
    lines.append(text)

def number(x):
    try:
        return float(x)
    except ValueError:
        return None

projects = list(dict.fromkeys(r["project"] for r in rows))

# Question 2: for each project, count dependencies with bugs, weak scores and missing scores
for limit in (4, 5):
    say("Weak means a Scorecard score below " + str(limit))
    say("project | project score | dependencies | with known bugs | weak | no score")
    for p in projects:
        deps = [r for r in rows if r["project"] == p]
        if deps[0]["dependency"] == "missing":
            say(p + " | " + deps[0]["project_score"] + " | no lockfile, data missing | | |")
            continue
        scores = [number(r["dependency_score"]) for r in deps]
        buggy = sum(1 for r in deps if int(r["bugs"]) > 0)
        weak = sum(1 for s in scores if s is not None and s < limit)
        miss = sum(1 for s in scores if s is None)
        say(p + " | " + deps[0]["project_score"] + " | " + str(len(deps)) + " | " + str(buggy)
            + " | " + str(weak) + " | " + str(miss) + " (" + str(round(100 * miss / len(deps))) + "%)")
    say()

# Question 3: dependencies used by 2 or more projects that have a bug, a low score or no score
used_by = defaultdict(set)
for r in rows:
    if r["dependency"] != "missing":
        used_by[r["dependency"]].add(r["project"])
say("Shared dependencies in 2 or more projects with a known bug, a score below 5, or no score")
say("dependency | projects | bugs | score")
for d in sorted(used_by, key=lambda d: -len(used_by[d])):
    if len(used_by[d]) < 2:
        continue
    d_rows = [r for r in rows if r["dependency"] == d]
    bugs = max(int(r["bugs"]) for r in d_rows)
    s = number(d_rows[0]["dependency_score"])
    if bugs > 0 or s is None or s < 5:
        say(d + " | " + ", ".join(sorted(used_by[d])) + " | " + str(bugs) + " | " + d_rows[0]["dependency_score"])

with open("results/summary.txt", "w") as f:
    for line in lines:
        print(line, file=f)
