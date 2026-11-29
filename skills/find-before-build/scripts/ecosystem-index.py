#!/usr/bin/env python3
"""Find small, unindexed projects in one ecosystem by what their README says, not by guessing their words.

  build  "<anchor>" [--since YYYY-MM-DD]   list every GitHub repo matching the anchor (e.g. "vscode extension")
                                           and fetch its README; cached, reused for 7 days
  search "<anchor>" "<wording>" ...        rank the cached repos against 5+ differently worded descriptions of
                                           the need; prints the top 100 to read

GitHub search returns at most 1,000 results per query, so the anchor is split by creation date until every slice fits.
Uses GITHUB_TOKEN or a logged-in `gh` when present (30 searches/min), else anonymous (10/min). READMEs come from
raw.githubusercontent.com, which is not metered. Ranking is BM25 per wording, fused by reciprocal rank. Stdlib only.
"""
import collections, concurrent.futures as cf, datetime as dt, json, math, os, re, subprocess, sys, time
import urllib.parse, urllib.request

CACHE = os.path.expanduser(os.environ.get("ECOSYSTEM_INDEX_CACHE", "~/.cache/ecosystem-index"))

def token():
    if os.environ.get("GITHUB_TOKEN"): return os.environ["GITHUB_TOKEN"]
    try: return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, timeout=10).stdout.strip() or None
    except Exception: return None

TOKEN = token()

def api(q, page=1):
    url = "https://api.github.com/search/repositories?" + urllib.parse.urlencode({"q": q, "per_page": 100, "page": page})
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "ecosystem-index"}
    if TOKEN: headers["Authorization"] = f"Bearer {TOKEN}"
    for wait in (2.2 if TOKEN else 6.5, 30, 65, 65):
        time.sleep(wait)
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30))
        except Exception as e: err = e
    raise RuntimeError(f"{q} page {page}: {err}")

def slices(anchor, lo, hi):
    q = f"{anchor} in:name,description,topics created:{lo}..{hi}"
    total = api(q)["total_count"]
    if total <= 1000 or lo == hi: yield q, total; return
    mid = lo + (hi - lo) / 2
    yield from slices(anchor, lo, mid)
    yield from slices(anchor, mid + dt.timedelta(days=1), hi)

def readme(repo):
    for name in ("README.md", "readme.md", "README.MD", "README.rst", "README"):
        try:
            with urllib.request.urlopen(f"https://raw.githubusercontent.com/{repo}/HEAD/{name}", timeout=20) as r:
                return r.read(3000).decode("utf-8", "replace")
        except Exception: continue
    return ""

def path(anchor): return os.path.join(CACHE, re.sub(r"[^a-z0-9]+", "-", anchor.lower()).strip("-") + ".json")

def build(anchor, since):
    p, t0 = path(anchor), time.time()
    # ponytail: whole rebuild after 7 days; refresh only repos pushed since the last build if rebuilds get slow
    if os.path.exists(p) and time.time() - os.path.getmtime(p) < 7 * 86400:
        print(f"cached: {p} ({len(json.load(open(p)))} repos)"); return
    repos = {}
    for q, total in slices(anchor, since, dt.date.today()):
        for page in range(1, min(10, -(-total // 100)) + 1):
            for r in api(q, page).get("items", []):
                repos[r["full_name"]] = {"stars": r["stargazers_count"], "pushed": (r.get("pushed_at") or r.get("created_at") or "")[:10],
                                         "topics": " ".join(r.get("topics") or []), "desc": r.get("description") or ""}
        print(f"  {q}: {total}", file=sys.stderr, flush=True)
    with cf.ThreadPoolExecutor(24) as ex:
        for name, text in zip(repos, ex.map(readme, list(repos))): repos[name]["readme"] = text
    os.makedirs(CACHE, exist_ok=True)
    json.dump(repos, open(p, "w"))
    print(f"{len(repos)} repos, {sum(1 for r in repos.values() if r['readme'])} READMEs -> {p} ({int(time.time() - t0)}s, "
          f"{'token' if TOKEN else 'anonymous'})")

STOP = set("a an and are as at be but by can do does for from has have how i if in into is it its just like me my no not of "
           "on or our out so that the their them then there these they this to want was we what when which who will with you your".split())
def words(t): return [re.sub(r"(ies|ing|ed|es|s|ly)$", "", w) if len(w) > 4 else w
                      for w in re.findall(r"[a-z][a-z0-9]+", t.lower()) if w not in STOP and len(w) > 2]

def search(anchor, wordings):
    repos = json.load(open(path(anchor)))
    names = list(repos)
    docs = [collections.Counter(words(f"{n.split('/')[1]} {r['desc']} {r['topics']} "
                                      + re.sub(r"https?://\S+|<[^>]+>", " ", r["readme"]))) for n, r in repos.items()]
    lens = [sum(d.values()) for d in docs]; avg = sum(lens) / len(lens); N = len(docs)
    df = collections.Counter(w for d in docs for w in d)
    fused = collections.Counter()
    for text in wordings:
        q = set(words(text))
        idf = {w: math.log(1 + (N - df[w] + .5) / (df[w] + .5)) for w in q}
        s = [sum(idf[w] * d[w] * 2.2 / (d[w] + 1.2 * (.25 + .75 * L / avg)) for w in q if w in d) for d, L in zip(docs, lens)]
        for pos, i in enumerate(sorted(range(N), key=lambda i: -s[i])[:2000]): fused[i] += 1 / (60 + pos)
    for rank, (i, _) in enumerate(fused.most_common(100), 1):
        r = repos[names[i]]
        first = next((l.strip("# ").strip() for l in re.sub(r"<[^>]+>|!\[[^\]]*\]\([^)]*\)", "", r["readme"]).splitlines()
                      if len(l.strip("# ").strip()) > 30), "")
        print(f"{rank:>3}. {names[i]} ★{r['stars']} pushed {r['pushed']} :: {r['desc'][:120]} | {first[:140]}")

if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == "build":
        since = dt.date.fromisoformat(a[a.index("--since") + 1]) if "--since" in a else dt.date(2008, 1, 1)
        build(a[1], since)
    elif len(a) >= 3 and a[0] == "search": search(a[1], a[2:])
    else: print(__doc__); sys.exit(2)
