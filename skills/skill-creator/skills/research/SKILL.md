---
name: skill-creator-research
description: "Research phase of skill-creator: find the best existing versions of a skill on GitHub, read their code and count their sub-skills, and safety-scan them. Use whenever starting a new skill or expanding an existing one, before any drafting. Do NOT use for writing the skill itself (that is the drafting phase)."
---

# Research (skill-creator phase 1)

Find the best existing versions of the skill before writing anything.

## Find the best versions

- Search GitHub for the skill by name and purpose; check the real star count via the GitHub API (`curl https://api.github.com/repos/<owner>/<repo>` → `stargazers_count`).
- Prefer the most-starred, best-maintained version; note renames (repos move).
- If the user shared a screenshot, link or name, start from that.

## Read — GitHub is research-only

1. Clone to /tmp ONLY: `git clone --depth 1 <repo-url> /tmp/<skill>-research`. Never clone into `~/workspace/` and never install or copy anything from GitHub into `~/.claude/skills/`.
2. Read the SKILL.md fully plus key files (sub-skills, scripts, references). For huge repos, read the README in full + representative files first, and say honestly how much was read.
3. Count the original's sub-skills/agents exactly and list them. Note its structure, its strengths, and where it depends on tools Muse does not have (Claude Code CLI, hooks, slash commands).
4. Delete the clone when done reading (`rm -rf /tmp/<skill>-research`).

## Safety scan

Scan everything read for: credentials, tokens, API keys, passwords, network calls (requests, urllib, socket, curl to strange hosts), deletion (`rm -rf`, `os.remove`, `shutil.rmtree`), exfiltration, obfuscated code. Note which parts of the original depend on tools that do NOT exist in Muse (e.g. local `claude -p` subprocess calls) so the drafting phase replaces them.

If anything looks suspicious: STOP, do not install or use it, and tell the user exactly what you found.

## Return

Report back: repo URL + real star count, original sub-skill count and list, what to keep, what must be replaced with Muse-native tools, and the safety verdict (clean / suspicious + what).
