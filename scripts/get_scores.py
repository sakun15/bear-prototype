import csv, json, urllib.request, urllib.error

# 1. All repos: the 5 projects and their dependencies, skipping missing ones
repos = set()
for row in csv.DictReader(open("projects.csv")):
    repos.add(row["repo"])
for row in csv.DictReader(open("data/repos.csv")):
    if row["repo"] != "missing":
        repos.add(row["repo"])

# 2. Score of one repo. Try the exact name first, then lowercase if it gives 404
def ask(name):
    url = "https://api.scorecard.dev/projects/github.com/" + name
    with urllib.request.urlopen(url, timeout=20) as r:
        d = json.load(r)
    return d["score"], d.get("date", ""), ""

def get_score(repo):
    try:
        return ask(repo)
    except urllib.error.HTTPError as e:
        if e.code == 404 and repo != repo.lower():
            try:
                return ask(repo.lower())
            except urllib.error.HTTPError as e2:
                return "missing", "", str(e2.code)
            except Exception:
                return "missing", "", "error"
        return "missing", "", str(e.code)
    except Exception:
        return "missing", "", "error"

# 3. Write every score to a CSV, with the reason when it is missing
rows = [(repo, *get_score(repo)) for repo in sorted(repos)]
with open("data/scores.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["repo", "score", "date", "reason"])
    w.writerows(rows)

missing = [r for r in rows if r[1] == "missing"]
print(len(rows), "repos,", len(rows) - len(missing), "with a score,", len(missing), "missing")
print("missing reasons:", {reason: sum(1 for r in missing if r[3] == reason) for reason in set(r[3] for r in missing)})
