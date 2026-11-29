# find-before-build

**Find it before you build it — including the projects search engines never show.**

An agent skill that runs before an agent designs or writes software. It searches for what already exists,
checks the best candidates against their actual code, and recommends adopting, extending or building.

Most skills like this search the web. The web ranks by popularity, so a two-star repository that does
exactly the job never appears. `find-before-build` searches where the code lives:

- **GitHub's own index, in the author's words, not the user's.** A user says "my tests fail randomly"; the
  author wrote "flaky test detector". The skill writes synonyms in four registers and runs many short queries,
  reading small result sets whole.
- **The whole ecosystem, ranked by meaning.** When the thing plugs into something (a VS Code extension, an
  Obsidian plugin, a pi extension), it lists every matching repository, fetches every README, and ranks them
  against five different wordings of the need. A project described in words nobody would guess still surfaces,
  because its README describes the problem.
- **What you already have.** It checks the agent's installed skills, plugins and packages first.

Two bundled scripts do the searching. Python 3 standard library only; no accounts, no API keys.

## Measured

Fresh agents with no prior context, one skill each, same model (Claude Opus 5.5), 29 Nov 2026.

| Skill | Local meeting assistant → `FrigadeHQ/yogurt` | Pi extension for tracking what you asked for → `panbergco/human-expectations` |
|---|---|---|
| none | missed | missed |
| [github-build-or-reuse](https://github.com/ghspain/github-build-or-reuse) | found, recommended | missed |
| [prior-art](https://github.com/kvadou/prior-art) | found, recommended | missed |
| [search-first](https://github.com/affaan-m/ecc) | missed | missed |
| **find-before-build** | **found, recommended** | **found, recommended (rank 1 of 10,689)** |

`human-expectations` has two stars, no topics, and is not on npm. It was absent from web search, GitHub keyword
search, GitHub code search and every public semantic index tried. Its one-line description shares no words
with how a user describes the need; only its README does.

Blind check of the ecosystem ranking: 15 random small pi extensions, each described by a separate model that
read only the README and was told not to reuse its words. 14 of 15 landed in the top 50 of 10,689, 8 in the
top 10, median rank 9.

## Install

The skill is one folder in the open [Agent Skills](https://agentskills.io) format:
`skills/find-before-build/` (`SKILL.md`, `scripts/`, `references/`).

**Claude Code**

```
/plugin marketplace add panbergco/find-before-build
/plugin install find-before-build@find-before-build
```

**Codex**

```
codex plugin marketplace add panbergco/find-before-build
```

Then install it from the plugin browser. Or as a plain skill:

```
git clone https://github.com/panbergco/find-before-build ~/.local/share/find-before-build
ln -s ~/.local/share/find-before-build/skills/find-before-build ~/.agents/skills/find-before-build
```

Invoke with `$find-before-build`, or just describe what you want to build.

**pi**

```
pi install git:github.com/panbergco/find-before-build
```

**oh-my-pi (omp)**

omp reads `~/.agents/skills/`, so the Codex symlink above covers it. Or link it into
`~/.omp/agent/skills/find-before-build`. Invoke with `/skill:find-before-build`.

**Google Antigravity**

```
agy plugin install https://github.com/panbergco/find-before-build
```

Or link the skill folder into `~/.gemini/config/skills/find-before-build` (read by the App, CLI and IDE).

**Any other agent** — copy or link `skills/find-before-build/` wherever your agent reads skills, or point its
`AGENTS.md` at `skills/find-before-build/SKILL.md`.

## Use it

Describe what you are about to build, or ask whether something exists. The skill fires on its own; name it
to force it. A thorough search takes 10–30 minutes, most of it the ecosystem index building in the background.

The scripts also work by hand:

```
# GitHub repository search without a token (paced, deduplicated, small result sets read whole)
python3 skills/find-before-build/scripts/github-search.py "flaky test detector" "pytest flaky"

# Index an ecosystem once (cached 7 days), then rank it against several wordings of the need
python3 skills/find-before-build/scripts/ecosystem-index.py build "vscode extension" --since 2024-01-01
python3 skills/find-before-build/scripts/ecosystem-index.py search "vscode extension" \
  "my tests fail randomly and I rerun CI until it passes" \
  "detect and quarantine flaky tests" "intermittent test failure tracking" \
  "rerun failed tests and flag nondeterminism" "stable reliable test suite"
```

A logged-in `gh` (or `GITHUB_TOKEN`) is used when present and makes indexing about three times faster.
The cache lives in `~/.cache/ecosystem-index` (override with `ECOSYSTEM_INDEX_CACHE`).

## Limits

- Ecosystem indexing needs a named ecosystem of up to about 30,000 repositories. Building it takes 10–20
  minutes. Broad categories such as "agent skills" (180,000+ repositories) are too large to index per search.
- Ranking depends on wording: five or more differently worded descriptions recover nearly everything;
  one or two can miss.
- GitHub only. GitLab, Codeberg and other forges are reached through web search.

## License

MIT
