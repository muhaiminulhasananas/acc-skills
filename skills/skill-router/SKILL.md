---
name: skill-router
description: "Use when deciding which skills a task needs — pick the single best skill, or the best combination of skills when that beats it, however many that takes, deciding how many by each skill's marginal gain, the synergies between skills, and when the next addition stops paying for itself — find or build a missing one, check the apps it needs, then do the work — the user never has to ask for a skill. Use whenever a task arrives and it is unclear which skill fits, when several skills could do the same job and the best one (or best combination) must be chosen, when a task needs several skills together, when a task also needs connected apps, when no local skill seems to cover it, when the user asks 'which skill should I use' or 'find a skill for this', or before starting any task whose skill is not obvious. Do NOT use when the task already names its skill (load that skill instead), or for a trivial one-line question — just answer it."
---

# Skill Router (Muse)

The meta-skill: for any task, find the right skills and apps — or build the skill and show what to connect — and then do the work. The user never has to ask for a skill. The router notices the gap, acquires the skill, and proceeds.

## The loop

1. **Route** — match the task to local skills, or decide no skill is needed. A task may split into parts, each with its own skill — parallel where independent, sequential where one feeds the next.
2. **Best pick** — score the candidates routing found per part, then run the combination-value analysis (marginal gain per added skill, named synergies, gain weighed against cost, stop when the next addition adds less than it costs), and pick the single best skill — or the combination of skills that genuinely beats it, however many that takes. Never more skills than the task gains from.
3. **Gap?** — if a part has no local skill, decide per part: reusable workflow (build a skill) or one-off (just do it).
4. **Connectors?** — name the apps the task needs and check each connection is live. Use connected apps directly; show the user what to connect if one is missing, and do the unblocked work first.
5. **Acquire** — find the best version on GitHub, read and safety-scan it, build a better Muse-native version, validate it.
6. **Hand over** — run the task with the skills and the connected apps and deliver the result.

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases run in order where one needs the previous result; independent parts and phases run in parallel — a missing skill or a missing connection never blocks the parts that can proceed. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

## Phases — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Routing | `skills/routing/SKILL.md` | Match task → local skills (live inventory), parts in parallel or in order, candidates per part, or none needed |
| 2. Best pick | `skills/best-pick/SKILL.md` | Score the candidates per part, run the combination-value analysis (marginal gain, synergy, cost, stop rule), pick the single best skill or the skill combo that beats it (however many skills that takes), with reasons and a stop reason |
| 3. Gap detection | `skills/gap-detection/SKILL.md` | Gap vs one-off, per part: build a skill, or just do the work |
| 4. Connectors | `skills/connectors/SKILL.md` | Name the apps needed, check each connection, use live ones, show what to connect |
| 5. Acquisition | `skills/acquisition/SKILL.md` | GitHub research → safety scan → build better → validate |
| 6. Handover | `skills/handover/SKILL.md` | Run the task with the skills and apps, report in one line, deliver |

## Example

Task: "গবেষণা করে রিপোর্ট বানিয়ে সজিবকে মেইল করো" (research a topic, write a report, email it to Example Reviewer).

- **Route** splits it into three parts: research / write / send.
- **Best pick** chooses deep-research → documents → email-management — each part's output feeds the next, and no single skill does all three.
- **Gap?** None — all three skills are local.
- **Connectors?** Gmail is connected, so the mail can go out.
- **Acquire** is skipped — nothing to build.
- **Hand over** delivers the report file and sends the mail, then reports the result in one line.

## Rules that never bend

- **Best pick, not most picks.** When several skills could do one part, score them and pick the single best — or the skill combination that clearly beats it, however many skills that takes. There is no cap on the number: use as many skills together as genuinely improve the output. Best-pick decides the set by combination value: each added skill must name its marginal gain on top of the set already chosen, synergies between skills must be named as a chain or a check, the gain is weighed against the cost of one more skill run, and the set stops growing when the next addition adds less than it costs — the stop reason is written down with the pick. A combo must name what each skill adds; a skill that adds nothing is not in the combo. Every pick carries one line of reasoning, so the choice is checkable.
- **Local first.** Always check local skills before looking anywhere else — `muse.skill_search` plus reading the local `SKILL.md` frontmatter. The inventory is live: re-read `~/.claude/skills/` and search at run time, never trust a cached or hardcoded list.
- **Never ask the user which skill to use.** Decide and proceed. The user's standing rule: figure out by yourself which skill fits and just do it.
- **One-off tasks get no skill — unless the quality gain is large.** If the task will not repeat and has no reusable shape, just do it with the tools at hand. But if a skill would make the output clearly better, the gain justifies the build even for a one-off. A small gain does not.
- **Best output is the goal.** Choose the path — direct, use a skill, or build one — that gives the best output, better than Claude AI / Claude Code. A skill is a means to a better output, never the goal itself. When in doubt, ask: would a skill make this output clearly better?
- **GitHub is research-only.** Clone to /tmp, read and scan, then delete. Never install or copy anything from GitHub into `~/.claude/skills/`. Never install a Claude Code skill as-is — its tools (`claude -p`, lifecycle hooks, slash commands) do not exist in Muse.
- **Safety scan before building.** Read the original's files; scan for credentials, tokens, network calls, deletion, exfiltration. If anything looks suspicious, STOP, tell the user, and do not build.
- **Validate before use.** Every acquired skill must pass `quick_validate.py` ("Skill is valid!") and show up in `muse.skill_search` before the task runs with it. Never deliver an unvalidated skill.
- **Build, then work — in one breath.** When a skill was built, say so in ONE line (name + what it does + validated), then do the actual work. The skill is never the deliverable; the task result is.
- **No propose-then-confirm.** Other routers ask the user to approve the plan first. This one does not — the user asked to never be asked. Proceed, and report what was done.
- **Never block the whole task on one missing piece.** One missing skill or one unconnected app never stops the rest — the parts that have what they need proceed while acquisition builds or the user connects.
- **Never connect an app yourself.** The user connects apps himself. Check connections, show what to connect and why, with the connect link — never sign in as him, never ask for a password.

## What this router is not

- It does not replace skill-creator — acquisition hands the build to skill-creator's rules, it does not re-invent them.
- It does not keep a catalog file — the live inventory (`~/.claude/skills/` + `muse.skill_search`) IS the catalog. A saved list goes stale; the filesystem does not.
- It does not connect apps itself — it checks each connection and shows the user what to connect; the user connects apps himself.
- It does not route trivial work — a one-line question, a single search, a single file read needs no skill and no routing ceremony.

## Communicating with the user

Explain in plain language, in the user's language. When a skill was missing and got built, one line only — then the work. When an app is missing, one short message — which app, why the task needs it, and the connect link — while the unblocked work still gets delivered. Never narrate the routing steps, the search queries, or the candidates considered. The user sees the result, not the plumbing.
