---
name: capturing
description: Save what matters before it is forgotten — turn a turn's durable facts into typed observations, needles first. Use whenever a turn produces a durable fact, preference, decision, correction or commitment. Do NOT use for one-off details, live facts, or anything secret — passwords, tokens, PINs and codes are never saved anywhere.
---

# Capturing — the observer's job, in Muse

The original claude-mem runs a second agent beside the working one: it watches the session, turns activity into short observations, and writes a summary when the session ends. In Muse there is no observer service — **you** are the observer. Before the turn ends, note what is worth keeping in your final report (memory files are read-only for you; the parent records it). Save at the end of the turn, not the middle: a half-formed fact captured early becomes a wrong fact remembered forever.

## What is worth saving

- Decisions the user made (what, why, when).
- Preferences and rules ("always call me the user", "never use 👍", "exam prep in Bengali").
- Commitments and deadlines (what, by when, for whom).
- People and relationships (who someone is, how the user refers to them).
- Corrections ("the partner email is X now, not Y").
- IDs and numbers the user will need again — only their own data, and only the ones that matter.

Not worth saving: one-off details, anything already in the file or record the user pointed at, live facts that change, and anything you are unsure of — an uncertain note is worse than no note.

## Type every observation

The original classifies observations so the important ones surface first. Type yours the same way — needles first:

| Type | Examples |
|---|---|
| `decision` | A choice the user made, with the reason |
| `preference` | A standing rule or like/dislike |
| `commitment` | A promise, deadline, or goal |
| `correction` | A fact that replaced an older one (say what it replaced) |
| `bugfix` | A problem found and how it was fixed |
| `security_alert` | A security event, a suspicious login, a boundary the user set |
| `sensitive` | Health, money, or relationship facts — true, but handled with care |
| `person` | Who someone is, nicknames, how the user refers to them |

A turn usually produces zero or one observation. Two or more means you are probably saving noise — re-check.

## Sensitivity

- `sensitive` observations are still recorded (the user asked for them to be remembered), but they are never volunteered into a search query, a form field, a file, or a message to anyone else. Memory is personal.
- **Never save:** passwords, tokens, PINs, OTPs, verification codes, or any secret — to memory, a file, or a log. If a turn involved a secret, record only that the step happened, never the value.

## How to write the note

One short note per observation, in your final report: the type, the fact in the user's own words where possible, when it happened, and the source (which message or file). A note nobody can trace back to its source is a rumour — if you cannot cite it, do not save it.

## Return contract

Hand back: the list of observations to record (typed, with sources), and anything you deliberately did NOT save, with one line saying why.
