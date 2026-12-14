import csv, json, os

# 1. Read the earlier results
repo_of = {r["package"].lower(): r["repo"] for r in csv.DictReader(open("data/repos.csv"))}
score_of = {r["repo"]: r["score"] for r in csv.DictReader(open("data/scores.csv"))}

# 2. One row for every runtime dependency of every project
rows = []
for p in csv.DictReader(open("projects.csv")):
    project_score = score_of.get(p["repo"], "missing")
    osv_file = "data/osv-runtime/" + p["name"] + ".osv.json"
    if not os.path.exists(osv_file):
        rows.append([p["name"], project_score, "missing", "", "", "", ""])
        continue
    for r in json.load(open(osv_file)).get("results", []):
        for pkg in r.get("packages", []):
            name = pkg["package"]["name"].lower()
            repo = repo_of.get(name, "missing")
            dep_score = score_of.get(repo, "missing")
            bugs = len(pkg.get("groups") or [])
            rows.append([p["name"], project_score, name, pkg["package"]["version"], bugs, repo, dep_score])

# 3. Write the table
os.makedirs("results", exist_ok=True)
with open("results/table.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["project", "project_score", "dependency", "version", "bugs", "dependency_repo", "dependency_score"])
    w.writerows(rows)
print(len(rows), "rows written to results/table.csv")
