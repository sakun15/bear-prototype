import csv, glob, json, urllib.request

# 1. Names of all Python packages in the runtime SBOMs
names = set()
for f in glob.glob("data/sbom-runtime/*.cdx.json"):
    for c in json.load(open(f)).get("components", []):
        if c.get("purl", "").startswith("pkg:pypi/"):
            names.add(c["name"].lower())

# 2. Link names to check first
PREFERRED = ["source", "source code", "code", "repository", "github", "homepage", "home"]

def find_repo(name):
    try:
        with urllib.request.urlopen("https://pypi.org/pypi/" + name + "/json", timeout=20) as r:
            info = json.load(r)["info"]
    except Exception:
        return "missing"
    urls = {k.lower(): v for k, v in (info.get("project_urls") or {}).items()}
    links = [urls[k] for k in PREFERRED if k in urls] + list(urls.values()) + [info.get("home_page") or ""]
    for link in links:
        if "github.com/" in link:
            parts = link.split("github.com/")[1].split("/")
            if len(parts) >= 2 and parts[0] != "sponsors":
                return parts[0] + "/" + parts[1].split("#")[0].removesuffix(".git")
    return "missing"

# 3. Find the repo of every package and write a CSV
rows = [(n, find_repo(n)) for n in sorted(names)]
with open("data/repos.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["package", "repo"])
    w.writerows(rows)

missing = [n for n, r in rows if r == "missing"]
print(len(rows), "packages,", len(rows) - len(missing), "with a GitHub repo,", len(missing), "missing")
print("missing:", missing)
