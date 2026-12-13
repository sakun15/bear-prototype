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

# Sawaal 2: har project ki dependencies mein kitni bug wali, kitni kamzor, kitni missing
for limit in (4, 5):
    say("Kamzor matlab Scorecard score " + str(limit) + " se kam")
    say("project | project score | dependencies | bug wali | kamzor | score missing")
    for p in projects:
        deps = [r for r in rows if r["project"] == p]
        if deps[0]["dependency"] == "missing":
            say(p + " | " + deps[0]["project_score"] + " | lockfile nahi, data missing | | |")
            continue
        scores = [number(r["dependency_score"]) for r in deps]
        buggy = sum(1 for r in deps if int(r["bugs"]) > 0)
        weak = sum(1 for s in scores if s is not None and s < limit)
        miss = sum(1 for s in scores if s is None)
        say(p + " | " + deps[0]["project_score"] + " | " + str(len(deps)) + " | " + str(buggy)
            + " | " + str(weak) + " | " + str(miss) + " (" + str(round(100 * miss / len(deps))) + "%)")
    say()

# Sawaal 3: jo dependency 2 ya zyada projects mein hai aur usme bug ya kam score ya missing score hai
used_by = defaultdict(set)
for r in rows:
    if r["dependency"] != "missing":
        used_by[r["dependency"]].add(r["project"])
say("Shared dependencies jinme bug, kam score (5 se kam) ya missing score hai")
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
