#!/usr/bin/env python3
"""Search GitHub repositories without a token, through github.com's own search page.

The page needs no login for repository search and does not count against the REST API's anonymous limit
(10 searches/minute). Every query word must appear in a repo's name, description or topics, so run several short
queries in different vocabulary rather than one long sentence.

Usage: ghsearch.py [--sort stars|updated|best] [--n 10] "query one" "query two" ...
Prints one line per repo, deduplicated across queries: owner/name, stars, last update, topics, description,
and which queries found it.
"""
import json, re, sys, time, urllib.parse, urllib.request

def search(q, sort, page=1):
    params = {"q": q, "type": "repositories", "p": page}
    if sort != "best": params.update({"s": sort, "o": "desc"})
    req = urllib.request.Request("https://github.com/search?" + urllib.parse.urlencode(params),
                                 headers={"User-Agent": "Mozilla/5.0", "Accept": "text/html"})
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
    for m in re.finditer(r'<script type="application/json"[^>]*>(.*?)</script>', html, re.S):
        if "hl_name" in m.group(1):
            p = json.loads(m.group(1))["payload"]["blackbirdSearchRoute"]
            return p.get("result_count"), p.get("results", [])
    return 0, []

def main():
    args, sort, n = sys.argv[1:], "best", 10
    if not args or args[0] in ("-h", "--help"): print(__doc__); return
    while args and args[0].startswith("--"):
        flag = args.pop(0)
        if flag == "--sort": sort = args.pop(0)
        elif flag == "--n": n = int(args.pop(0))
    seen = {}
    for i, q in enumerate(args):
        if i: time.sleep(7)
        total = results = None
        for wait in (0, 30, 60):
            time.sleep(wait)
            try: total, results = search(q, sort); break
            except Exception as e: err = e
        if results is None: print(f"! {q!r}: {err} (rate-limited or offline; continue with other channels)"); continue
        # A small result set is read whole (10 per page): a fit ranked 14th is still a fit.
        pages = min(5, -(-(total or 0) // 10)) if (total or 0) <= 50 else 1
        for page in range(2, pages + 1):
            time.sleep(7)
            try: results += search(q, sort, page)[1]
            except Exception: break
        print(f"# {q!r}: {total} repos" + (" (all read)" if (total or 0) <= 50 else " (top shown; narrow with a second word)"))
        for rank, r in enumerate(results if (total or 0) <= 50 else results[:n], 1):
            repo = r["repo"]["repository"]
            name = f"{repo['owner_login']}/{repo['name']}"
            if name not in seen:
                seen[name] = {"stars": r.get("followers"), "updated": str(repo.get("updated_at", ""))[:10],
                              "topics": r.get("topics") or [], "archived": r.get("archived"),
                              "desc": re.sub("<[^>]+>", "", r.get("hl_trunc_description") or ""), "hits": []}
            seen[name]["hits"].append(f"{i + 1}#{rank}")
    print()
    for name, s in sorted(seen.items(), key=lambda kv: (-len(kv[1]["hits"]), -(kv[1]["stars"] or 0))):
        flag = " ARCHIVED" if s["archived"] else ""
        print(f"{name} ★{s['stars']} upd {s['updated']}{flag} [{','.join(s['hits'])}] {' '.join(s['topics'][:5])} :: {s['desc'][:110]}")

if __name__ == "__main__":
    main()
