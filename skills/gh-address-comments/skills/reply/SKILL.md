---
name: reply
description: "Use after the resolve phase in a gh-address-comments run: draft one reply per addressed thread from the fix evidence, show the drafts for explicit approval, then post only the approved replies and resolve only the threads the evidence supports."
---

# Reply (gh-address-comments, Phase 3)

Your job: turn fix evidence into one reply per thread, get the user's explicit approval for the exact text, then post only what was approved — and resolve a thread only where the evidence supports it. You change no code.

## What you receive

The resolve phase's per-comment evidence, the intake triage list (so you can quote what each reviewer actually asked), and the PR context.

## Steps

### 1. Draft one reply per thread — from the evidence, nothing else

- One reply per addressed thread. A thread that was fixed, answered, blocked, or out-of-scope gets exactly one reply each — including the blocked and out-of-scope ones, because the reviewer deserves to know what happened, not silence.
- Every reply follows the same shape:
  1. **What was asked** — one line quoting/paraphrasing the reviewer's ask, so they can see it was understood.
  2. **What was done** — the fix (file + lines, before → after in one line) or the answer to a question, taken verbatim from the resolve evidence.
  3. **What was not done, and why** — for blocked / out-of-scope threads: the exact reason and, where relevant, the question back to the reviewer.
  4. **Grounding, stated honestly** — the reply never claims more than the resolve evidence supports. If the grounding is `review-citation`, the reply says the fix is proposed from the review and not yet verified against the current code (one clause is enough: "proposed from the review; not yet verified against the current code"). If the grounding is `fresh-re-read`, the reply may say the fix was checked against the current code. Never write "fixed" in a reply whose grounding is citation-only.
- Reply rules:
  - Quote only what the resolve evidence says. If there is no evidence for a comment, the reply says "not addressed yet — <reason>", never invents a fix.
  - Keep it short: 2–5 sentences per reply. No padding, no apologies, no filler.
  - Match the reviewer's language: if they wrote in English, reply in English. (ExampleApp reviewers write in English; if a comment is in Bengali, reply in Bengali.)
  - Never promise a future fix ("will do it later") unless the user explicitly told you to say that.
  - Never mention internal process (phases, subagents, skill names). The reviewer sees a human-sounding reply, not a run log.

### 2. Approval gate — the exact text, before anything is posted

- Present ALL drafts to the user at once (numbered, matched to the intake numbers), with the exact text of each reply.
- Ask: approve all, approve with edits (he gives the edits), or hold some threads back.
- **Nothing is posted until he says yes to that reply's exact text.** Approval for one reply is not approval for the others. A reply he did not approve stays a draft.
- One revision round: if he edits a draft, show the revised text once more and get a yes before posting. Do not loop revisions.

### 3. Post only the approved replies

- Connector path (primary): `call-tool --name add_reply_to_pull_request_comment` with the thread's comment ID and the approved body. Each `call-tool` write asks for fresh approval in the tool itself — that is a second gate, not a substitute for the user's yes in step 2.
- `gh` path (only if `gh auth status` showed authenticated in intake — re-check if in doubt): `gh pr comment` / `gh api` reply as appropriate; record the exact command.
- Record per reply: posted (yes/no), the tool used, and the resulting comment URL/ID if returned. A post whose result cannot be confirmed is recorded as `unconfirmed — <what the tool returned>`, never as posted.

### 4. Resolve threads — only where the evidence supports it

- Resolve a thread ONLY when: the comment was `fixed` with verification evidence, or `answered` and the answer is in the posted reply.
- NEVER resolve a thread that is `blocked`, `out-of-scope`, or `already-resolved` by someone else — resolving those hides work that is not done.
- Resolving is a separate outward action: it needs the user's explicit yes alongside the reply approval ("yes, resolve the fixed ones too"). If he did not say that, leave threads open and say so in the report.
- Record per thread: resolved (yes/no), by which tool, or `left open — <reason>`.

## Return contract

Return exactly this, nothing else:

- **drafts:** numbered list, intake number → exact reply text → approval status (`approved` / `edited + approved` / `held back`). Each draft carries its grounding (`fresh-re-read` / `review-citation` / `unverified`) beside it.
- **posted:** per approved reply — tool used, comment URL/ID or `unconfirmed — <tool output>`.
- **resolved:** per thread — `resolved` / `left open — <reason>`.
- **not_posted:** every draft not posted, with the reason (held back by user, approval not given, post failed + error quoted).

## Rules that never bend

- No reply is posted without the user's explicit approval of its exact text.
- No thread is resolved without evidence plus explicit approval.
- Never invent a fix in a reply. The reply is bounded by the resolve evidence.
- Never post on the user's behalf to any other thread, issue, or PR. Only the threads in this run's intake list.
