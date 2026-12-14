import csv, json, urllib.request
from collections import defaultdict

# 1. Repos that already have a Scorecard score
repos = [r["repo"] for r in csv.DictReader(open("data/scores.csv")) if r["score"] != "missing"]

# 2. Ask the Scorecard API for the checks of one repo. Exact name first, then lowercase
def ask(name):
    url = "https://api.scorecard.dev/projects/github.com/" + name
    with urllib.request.urlopen(url, timeout=20) as r:
        return json.load(r)

def get_checks(repo):
    for name in (repo, repo.lower()):
        try:
            return ask(name).get("checks", [])
        except Exception:
            pass
    return []

# 3. Save the score of every check for every repo
rows = []
no_checks = 0
for repo in repos:
    checks = get_checks(repo)
    if not checks:
        no_checks += 1
    for c in checks:
        rows.append([repo, c["name"], c["score"]])

with open("data/checks.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["repo", "check", "score"])
    w.writerows(rows)

# 4. For every check, count how many repos score low on it
scores_of = defaultdict(list)
for repo, check, score in rows:
    scores_of[check].append(score)

def low_share(check):
    real = [s for s in scores_of[check] if s >= 0]
    return sum(1 for s in real if s < 5) / len(real) if real else 0

lines = []
def say(text=""):
    print(text)
    lines.append(text)

say("Scorecard checks for " + str(len(repos) - no_checks) + " repos. Low means a check score below 5. -1 means Scorecard could not decide.")
say("check | repos with a result | low | percent low | could not decide")
for check in sorted(scores_of, key=low_share, reverse=True):
    real = [s for s in scores_of[check] if s >= 0]
    low = sum(1 for s in real if s < 5)
    say(check + " | " + str(len(real)) + " | " + str(low) + " | " + str(round(100 * low_share(check))) + "% | " + str(len(scores_of[check]) - len(real)))
if no_checks:
    say()
    say(str(no_checks) + " repos gave no checks this time.")

with open("results/checks_summary.txt", "w") as f:
    for line in lines:
        print(line, file=f)
